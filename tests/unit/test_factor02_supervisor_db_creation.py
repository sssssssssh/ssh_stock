"""Deterministic regression tests for FACTOR-02 database creation window handling."""

import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from scripts import factor02_measurement as measurement
from scripts import factor02_supervisor as supervisor
from tests.unit.test_factor02_wave_launcher import sample


class _FakeClock:
    def __init__(self, start=1000.0):
        self.now = start

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class DatabaseCreationRaceRegressionTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.run_id = str(uuid4())
        self.wave_id = str(uuid4())
        self.db_name = "f02_" + "a" * 32 + "_test"
        self.config = dict(
            run_id=self.run_id,
            wave_id=self.wave_id,
            harness_sha="1" * 40,
            output_name="arm-1.json",
            app_id="2" * 64,
            pg_id="3" * 64,
            marker=self.wave_id,
            system_identifier="123456789",
            vhdx="synthetic.vhdx",
            arm_deadline_monotonic=2800.0,
        )

    def _intent_payload(self, **overrides):
        base = dict(
            run_id=self.run_id,
            database=self.db_name,
            app_id=self.config["app_id"],
            pg_id=self.config["pg_id"],
            marker=self.wave_id,
            system_identifier=self.config["system_identifier"],
            harness_sha=self.config["harness_sha"],
            execution_identity=dict(
                run_id=self.run_id,
                wave_id=self.wave_id,
                app_id=self.config["app_id"],
                pg_id=self.config["pg_id"],
                marker=self.wave_id,
                system_identifier=self.config["system_identifier"],
                harness_sha=self.config["harness_sha"],
            ),
        )
        base.update(overrides)
        return base

    def _created_payload(self, **overrides):
        base = self._intent_payload(oid=16390, owner="factor02_owner")
        base.update(overrides)
        return base

    def _observer(self, *, clock, app_state=None, query_fn=None):
        obs = supervisor.LiveObservation(self.config, self.root, self.root)
        obs.pg_identity_checked = True
        state_holder = [app_state or {"State": {"Running": True, "OOMKilled": False, "Pid": 42}}]
        pg_state = {"State": {"Running": True, "OOMKilled": False, "Pid": 99}}
        stats_json = "\n".join([
            json.dumps({"ID": self.config["app_id"], "MemUsage": "100MiB / 4GiB",
                        "CPUPerc": "10.0%"}),
            json.dumps({"ID": self.config["pg_id"], "MemUsage": "100MiB / 3GiB",
                        "CPUPerc": "1.0%"}),
        ])
        cg_out = "1048576\n2097152\nusage_usec 123\noom 0\noom_kill 0"

        def fake_docker(*args, **kwargs):
            if args[0] == "stats":
                return stats_json
            if args[0] == "exec" and args[2] == "cat":
                return cg_out
            if args[0] == "exec" and args[2] == "df":
                return f"Avail\n{20 * measurement.GIB}"
            raise AssertionError(f"unexpected docker call: {args}")

        if query_fn is None:
            def query_fn(sql, database):
                self.assertEqual(database, self.db_name)
                return json.dumps({"bytes": 4096, "oid": 16390, "owner": "factor02_owner"})

        obs.inspected = lambda: (state_holder[0], pg_state)
        obs.query = query_fn
        return obs, state_holder, fake_docker

    def _collect_once(self, obs, clock, fake_docker):
        base_host = sample()
        with (
            patch.object(supervisor.time, "monotonic", clock),
            patch.object(supervisor, "host_preflight", lambda *a, **k: dict(base_host)),
            patch.object(supervisor, "docker", fake_docker),
            patch.object(supervisor, "sample_app_rss", lambda _id: 50 * 1024),
        ):
            return obs._collect()

    def test_75ms_window_pending_then_confirmed_and_guard_accepts_not_yet_available(self):
        clock = _FakeClock(1000.0)
        obs, _, fake_docker = self._observer(clock=clock)
        # Poll 0: NO_INTENT before db-intent.json exists
        s0 = self._collect_once(obs, clock, fake_docker)
        self.assertEqual(obs.db_creation_state, "NO_INTENT")
        self.assertEqual(s0["db_creation_state"], "NO_INTENT")
        self.assertEqual(s0["db_bytes"], 0)
        guard = measurement.ResourceGuard(
            "Smoke", s0, wave_started=990.0, arm_started=995.0,
            wave_growth_start=dict(logical=s0["logical"], allocated=s0["allocated"],
                                   identity=s0["identity"]),
        )
        guard.check(s0, now=clock(), preflight=True)

        # App writes db-intent.json; Supervisor polls during 75ms CREATE DATABASE window
        clock.advance(5.0)
        (self.root / "arm-1.db-intent.json").write_text(
            json.dumps(self._intent_payload()), encoding="utf-8"
        )
        s1 = self._collect_once(obs, clock, fake_docker)
        self.assertEqual(obs.db_creation_state, "CREATION_PENDING")
        self.assertEqual(s1["db_creation_state"], "CREATION_PENDING")
        self.assertEqual(s1["db_bytes"], "NOT_YET_AVAILABLE")
        # Resource sampling continues (CPU/RAM/disk/VHDX) and ResourceGuard passes
        self.assertGreater(s1["app_rss"], 0)
        self.assertGreater(s1["app_bytes"], 0)
        guard.check(s1, now=clock())

        # Another poll 0.075s later: App has finished CREATE DATABASE and written db-created.json
        clock.advance(0.075)
        (self.root / "arm-1.db-created.json").write_text(
            json.dumps(self._created_payload()), encoding="utf-8"
        )
        s2 = self._collect_once(obs, clock, fake_docker)
        self.assertEqual(obs.db_creation_state, "CREATION_CONFIRMED")
        self.assertEqual(s2["db_creation_state"], "CREATION_CONFIRMED")
        self.assertEqual(s2["db_bytes"], 4096)
        guard.check(s2, now=clock())

    def test_immediate_intent_and_created_transitions_directly_to_confirmed(self):
        clock = _FakeClock(1000.0)
        obs, _, fake_docker = self._observer(clock=clock)
        (self.root / "arm-1.db-intent.json").write_text(
            json.dumps(self._intent_payload()), encoding="utf-8"
        )
        (self.root / "arm-1.db-created.json").write_text(
            json.dumps(self._created_payload()), encoding="utf-8"
        )
        sample_out = self._collect_once(obs, clock, fake_docker)
        self.assertEqual(obs.db_creation_state, "CREATION_CONFIRMED")
        self.assertEqual(sample_out["db_bytes"], 4096)

    def test_bounded_pending_wait_never_resets_and_times_out_at_deadline(self):
        clock = _FakeClock(1000.0)
        obs, _, fake_docker = self._observer(clock=clock)
        (self.root / "arm-1.db-intent.json").write_text(
            json.dumps(self._intent_payload()), encoding="utf-8"
        )
        # First observation at t=1000.0 sets absolute first_seen
        s1 = self._collect_once(obs, clock, fake_docker)
        self.assertEqual(s1["db_bytes"], "NOT_YET_AVAILABLE")
        self.assertEqual(obs.db_intent_first_seen, 1000.0)

        # Continues waiting safely within 30s bound without resetting first_seen
        for step in (5.0, 10.0, 14.0):
            clock.advance(step)
            s_mid = self._collect_once(obs, clock, fake_docker)
            self.assertEqual(s_mid["db_creation_state"], "CREATION_PENDING")
            self.assertEqual(s_mid["db_bytes"], "NOT_YET_AVAILABLE")
            self.assertEqual(obs.db_intent_first_seen, 1000.0)

        # Exceeding 30s absolute deadline fails deterministically
        clock.advance(2.0)  # t = 1031.0 > 1030.0
        with self.assertRaisesRegex(ValueError, "^F02_DATABASE_CREATION_TIMEOUT$"):
            self._collect_once(obs, clock, fake_docker)
        self.assertEqual(obs.db_creation_state, "CREATION_TIMEOUT")

    def test_created_appearing_after_30s_deadline_still_times_out(self):
        clock = _FakeClock(1000.0)
        obs, _, fake_docker = self._observer(clock=clock)
        (self.root / "arm-1.db-intent.json").write_text(
            json.dumps(self._intent_payload()), encoding="utf-8"
        )
        s1 = self._collect_once(obs, clock, fake_docker)
        self.assertEqual(s1["db_creation_state"], "CREATION_PENDING")
        # db-created.json appears AFTER 30s deadline (t=1031.0 > 1030.0)
        clock.advance(31.0)
        (self.root / "arm-1.db-created.json").write_text(
            json.dumps(self._created_payload()), encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "^F02_DATABASE_CREATION_TIMEOUT$"):
            self._collect_once(obs, clock, fake_docker)
        self.assertEqual(obs.db_creation_state, "CREATION_TIMEOUT")

    def test_arm_deadline_stricter_than_30s_is_enforced_for_pending_and_late_created(self):
        for write_created in (False, True):
            with self.subTest(write_created=write_created):
                for name in ("arm-1.db-intent.json", "arm-1.db-created.json"):
                    p = self.root / name
                    if p.exists():
                        p.unlink()
                # arm_deadline=1340 -> arm_deadline - 330 = 1010 (< first_seen + 30 = 1030)
                self.config["arm_deadline_monotonic"] = 1340.0
                clock = _FakeClock(1000.0)
                obs, _, fake_docker = self._observer(clock=clock)
                (self.root / "arm-1.db-intent.json").write_text(
                    json.dumps(self._intent_payload()), encoding="utf-8"
                )
                self._collect_once(obs, clock, fake_docker)
                clock.advance(11.0)  # t = 1011.0 > 1010.0
                if write_created:
                    (self.root / "arm-1.db-created.json").write_text(
                        json.dumps(self._created_payload()), encoding="utf-8"
                    )
                with self.assertRaisesRegex(ValueError, "^F02_DATABASE_CREATION_TIMEOUT$"):
                    self._collect_once(obs, clock, fake_docker)
                self.assertEqual(obs.db_creation_state, "CREATION_TIMEOUT")

    def test_app_exit_or_failure_during_pending_fails_immediately(self):
        clock = _FakeClock(1000.0)
        obs, state_holder, fake_docker = self._observer(clock=clock)
        (self.root / "arm-1.db-intent.json").write_text(
            json.dumps(self._intent_payload()), encoding="utf-8"
        )
        self._collect_once(obs, clock, fake_docker)
        clock.advance(1.0)
        state_holder[0] = {"State": {"Running": False, "OOMKilled": False, "Pid": 0}}
        with self.assertRaisesRegex(ValueError, "^F02_DATABASE_CREATION_UNCONFIRMED$"):
            self._collect_once(obs, clock, fake_docker)
        self.assertEqual(obs.db_creation_state, "CREATION_FAILED")

    def test_user_cancel_during_pending_stops_safely(self):
        clock = _FakeClock(1000.0)
        obs, _, fake_docker = self._observer(clock=clock)
        (self.root / "arm-1.db-intent.json").write_text(
            json.dumps(self._intent_payload()), encoding="utf-8"
        )
        (self.root / "cancel.request").write_text("cancel", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "^F02_USER_CANCEL$"):
            self._collect_once(obs, clock, fake_docker)

    def test_created_before_intent_rejected(self):
        clock = _FakeClock(1000.0)
        obs, _, fake_docker = self._observer(clock=clock)
        (self.root / "arm-1.db-created.json").write_text(
            json.dumps(self._created_payload()), encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "^F02_DATABASE_CREATION_UNCONFIRMED$"):
            self._collect_once(obs, clock, fake_docker)
        self.assertEqual(obs.db_creation_state, "CREATION_IDENTITY_INVALID")

    def test_mismatched_intent_created_oid_owner_corrupt_or_missing_db_rejected(self):
        cases = [
            ("intent_wrong_run", self._intent_payload(run_id=str(uuid4())), None,
             None, "F02_DATABASE_OWNERSHIP"),
            ("created_wrong_run", self._intent_payload(),
             self._created_payload(run_id=str(uuid4())), None, "F02_DATABASE_OWNERSHIP"),
            ("created_wrong_wave", self._intent_payload(),
             self._created_payload(marker=str(uuid4())), None, "F02_DATABASE_OWNERSHIP"),
            ("created_wrong_db_name", self._intent_payload(),
             self._created_payload(database="f02_" + "b" * 32 + "_test"),
             None, "F02_DATABASE_IDENTITY"),
            ("created_wrong_owner", self._intent_payload(),
             self._created_payload(owner="postgres"), None, "F02_DATABASE_OWNERSHIP"),
            ("pg_oid_mismatch", self._intent_payload(), self._created_payload(),
             lambda _s, _d: json.dumps({"bytes": 4096, "oid": 99999, "owner": "factor02_owner"}),
             "F02_DATABASE_IDENTITY"),
            ("pg_owner_mismatch", self._intent_payload(), self._created_payload(),
             lambda _s, _d: json.dumps({"bytes": 4096, "oid": 16390, "owner": "other_role"}),
             "F02_DATABASE_OWNERSHIP"),
            ("pg_missing_db", self._intent_payload(), self._created_payload(),
             lambda _s, _d: (_ for _ in ()).throw(ValueError("F02_DOCKER_UNAVAILABLE")),
             "F02_DOCKER_UNAVAILABLE"),
        ]
        for label, intent_data, created_data, query_fn, expected_code in cases:
            with self.subTest(label=label):
                for name in ("arm-1.db-intent.json", "arm-1.db-created.json"):
                    p = self.root / name
                    if p.exists():
                        p.unlink()
                clock = _FakeClock(1000.0)
                obs, _, fake_docker = self._observer(clock=clock, query_fn=query_fn)
                (self.root / "arm-1.db-intent.json").write_text(
                    json.dumps(intent_data), encoding="utf-8"
                )
                if created_data is not None:
                    (self.root / "arm-1.db-created.json").write_text(
                        json.dumps(created_data), encoding="utf-8"
                    )
                with self.assertRaisesRegex(ValueError, f"^{expected_code}$"):
                    self._collect_once(obs, clock, fake_docker)

        # Corrupt db-created.json rejected
        (self.root / "arm-1.db-intent.json").write_text(
            json.dumps(self._intent_payload()), encoding="utf-8"
        )
        (self.root / "arm-1.db-created.json").write_text("{corrupt-json", encoding="utf-8")
        clock = _FakeClock(1000.0)
        obs, _, fake_docker = self._observer(clock=clock)
        with self.assertRaisesRegex(ValueError, "^F02_DATABASE_CREATION_UNCONFIRMED$"):
            self._collect_once(obs, clock, fake_docker)

    def test_resource_guard_rejects_fake_zero_or_unscoped_not_yet_available(self):
        base = sample()
        guard = measurement.ResourceGuard(
            "Smoke", base, wave_started=0.0, arm_started=0.0,
            wave_growth_start=dict(logical=base["logical"], allocated=base["allocated"],
                                   identity=base["identity"]),
        )
        # Preflight NEVER allows NOT_YET_AVAILABLE
        with self.assertRaisesRegex(ValueError, "^F02_RESOURCE_INVALID$"):
            guard.check(
                dict(base, db_bytes="NOT_YET_AVAILABLE", db_creation_state="CREATION_PENDING"),
                now=base["sampled"], preflight=True,
            )
        # Without CREATION_PENDING, NOT_YET_AVAILABLE is rejected
        with self.assertRaisesRegex(ValueError, "^F02_RESOURCE_INVALID$"):
            guard.check(dict(base, db_bytes="NOT_YET_AVAILABLE"), now=base["sampled"])
        # CREATION_PENDING with numeric 0 is rejected (unknown DB size cannot be logged as 0)
        with self.assertRaisesRegex(ValueError, "^F02_RESOURCE_INVALID$"):
            guard.check(
                dict(base, db_bytes=0, db_creation_state="CREATION_PENDING"),
                now=base["sampled"],
            )
        # Terminal check NEVER accepts NOT_YET_AVAILABLE
        with self.assertRaisesRegex(ValueError, "^F02_TERMINAL_METRICS_UNKNOWN$"):
            guard.check_terminal(
                base,
                {"rss_peak": 100, "peak": 100, "cpu_usec": 10, "oom": False},
                {"peak": 100, "cpu_usec": 10, "oom": False},
                "NOT_YET_AVAILABLE", 10.0, now=10.0,
            )

    def test_cleanup_refuses_drop_when_db_created_missing_despite_intent(self):
        clock = _FakeClock(1000.0)
        obs, _, _ = self._observer(clock=clock)
        # CREATE DATABASE may have succeeded in PG, but App exited before db-created.json
        (self.root / "arm-1.db-intent.json").write_text(
            json.dumps(self._intent_payload()), encoding="utf-8"
        )
        dropped = []
        obs.query = lambda sql, db: dropped.append((sql, db)) or "0"
        with self.assertRaises(FileNotFoundError):
            obs.cleanup(deadline=time.monotonic() + 2000.0, guard=None)
        self.assertEqual(dropped, [])


if __name__ == "__main__":
    unittest.main()
