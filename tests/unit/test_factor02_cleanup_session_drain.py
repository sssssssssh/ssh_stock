"""Deterministic RED/GREEN tests for FACTOR-02 database exit session drain."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from scripts import factor02_measurement as measurement
from scripts import factor02_runtime_contract as runtime
from scripts import factor02_supervisor as supervisor
from tests.unit.test_factor02_wave_launcher import sample


class _FakeClock:
    def __init__(self, start=1000.0):
        self.now = start
        self.sleeps = []

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


class CleanupSessionDrainTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.run_id = str(uuid4())
        self.wave_id = str(uuid4())
        self.root_job_id = str(uuid4())
        self.db_name = "f02_" + "a" * 32 + "_test"
        self.config = dict(
            arm_index=7,
            scale="Medium",
            run_id=self.run_id,
            wave_id=self.wave_id,
            harness_sha="1" * 40,
            output_name="arm-7.json",
            app_id="2" * 64,
            pg_id="3" * 64,
            marker=self.wave_id,
            system_identifier="123456789",
            vhdx="synthetic.vhdx",
            arm_deadline_monotonic=5500.0,
        )

    def _observer(self, query_fn):
        obs = supervisor.LiveObservation(self.config, self.root, self.root)
        obs.root_id = self.root_job_id
        obs.query = query_fn
        return obs

    def _write_terminal_evidence(self):
        created = dict(
            run_id=self.run_id,
            database=self.db_name,
            oid=30468,
            owner="factor02_owner",
            marker=self.wave_id,
            system_identifier=self.config["system_identifier"],
            app_id=self.config["app_id"],
            pg_id=self.config["pg_id"],
        )
        (self.root / "arm-7.db-intent.json").write_text(json.dumps(created), encoding="utf-8")
        (self.root / "arm-7.db-created.json").write_text(json.dumps(created), encoding="utf-8")
        report = dict(
            run_id=self.run_id,
            factor02=dict(run_id=self.run_id, status="COMPLETE", commit="CONFIRMED"),
            root_measurement=dict(wall_seconds=238.0),
        )
        (self.root / "arm-7.json").write_text(json.dumps(report), encoding="utf-8")
        terminal = dict(
            run_id=self.run_id,
            harness_sha=self.config["harness_sha"],
            rss_peak=100 * 1024**2,
            peak=120 * 1024**2,
            cpu_usec=500000,
            oom=False,
        )
        (self.root / "arm-7.executor-final.json").write_text(
            json.dumps(terminal), encoding="utf-8"
        )

    def test_initial_zero_sessions_requires_two_consecutive_confirmations(self):
        clock = _FakeClock(1000.0)
        calls = []

        def query(sql, db):
            calls.append((sql, db))
            return json.dumps([])

        obs = self._observer(query)
        drain = obs._drain_database_sessions(
            self.db_name, 1200.0, clock=clock, sleep=clock.sleep
        )
        self.assertEqual(drain["status"], "CONFIRMED")
        self.assertEqual(drain["polls"], 2)
        self.assertEqual(drain["zero_confirmations"], 2)
        self.assertEqual(drain["total_sessions"], 0)
        self.assertEqual(drain["client_backend_count"], 0)
        self.assertEqual(drain["autovacuum_worker_count"], 0)
        self.assertEqual(drain["other_backend_count"], 0)
        self.assertEqual(len(calls), 2)

    def test_transient_client_backend_drains_and_confirms(self):
        clock = _FakeClock(1000.0)
        responses = iter([
            json.dumps([{"backend_type": "client backend", "count": 1}]),
            json.dumps([]),
            json.dumps([]),
        ])
        obs = self._observer(lambda _sql, _db: next(responses))
        drain = obs._drain_database_sessions(
            self.db_name, 1200.0, clock=clock, sleep=clock.sleep
        )
        self.assertEqual(drain["status"], "CONFIRMED")
        self.assertEqual(drain["polls"], 3)
        self.assertEqual(drain["total_sessions"], 0)
        self.assertEqual(drain["zero_confirmations"], 2)
        self.assertEqual(drain["max_client_backend_count"], 1)

    def test_non_consecutive_zero_resets_confirmation_counter(self):
        clock = _FakeClock(1000.0)
        responses = iter([
            json.dumps([]),
            json.dumps([{"backend_type": "autovacuum worker", "count": 1}]),
            json.dumps([]),
            json.dumps([]),
        ])
        obs = self._observer(lambda _sql, _db: next(responses))
        drain = obs._drain_database_sessions(
            self.db_name, 1200.0, clock=clock, sleep=clock.sleep
        )
        self.assertEqual(drain["status"], "CONFIRMED")
        self.assertEqual(drain["polls"], 4)
        self.assertEqual(drain["zero_confirmations"], 2)
        self.assertEqual(drain["max_autovacuum_worker_count"], 1)

    def test_persistent_client_backend_times_out_without_drop(self):
        clock = _FakeClock(1000.0)
        obs = self._observer(
            lambda _sql, _db: json.dumps([{"backend_type": "client backend", "count": 2}])
        )
        with self.assertRaisesRegex(ValueError, "^F02_DATABASE_SESSION_DRAIN_TIMEOUT$"):
            obs._drain_database_sessions(
                self.db_name, 1200.0, clock=clock, sleep=clock.sleep
            )
        self.assertEqual(obs.last_session_drain["status"], "TIMEOUT")
        self.assertEqual(obs.last_session_drain["client_backend_count"], 2)
        self.assertEqual(obs.last_session_drain["total_sessions"], 2)
        self.assertEqual(obs.last_session_drain["zero_confirmations"], 0)
        self.assertGreaterEqual(obs.last_session_drain["elapsed_seconds"], 10.0)

    def test_persistent_autovacuum_worker_is_never_ignored(self):
        clock = _FakeClock(1000.0)
        obs = self._observer(
            lambda _sql, _db: json.dumps([{"backend_type": "autovacuum worker", "count": 1}])
        )
        with self.assertRaisesRegex(ValueError, "^F02_DATABASE_SESSION_DRAIN_TIMEOUT$"):
            obs._drain_database_sessions(
                self.db_name, 1200.0, clock=clock, sleep=clock.sleep
            )
        self.assertEqual(obs.last_session_drain["status"], "TIMEOUT")
        self.assertEqual(obs.last_session_drain["autovacuum_worker_count"], 1)
        self.assertEqual(obs.last_session_drain["total_sessions"], 1)

    def test_persistent_other_backend_cannot_bypass_zero_requirement(self):
        clock = _FakeClock(1000.0)
        obs = self._observer(
            lambda _sql, _db: json.dumps([{"backend_type": "background worker", "count": 1}])
        )
        with self.assertRaisesRegex(ValueError, "^F02_DATABASE_SESSION_DRAIN_TIMEOUT$"):
            obs._drain_database_sessions(
                self.db_name, 1200.0, clock=clock, sleep=clock.sleep
            )
        self.assertEqual(obs.last_session_drain["status"], "TIMEOUT")
        self.assertEqual(obs.last_session_drain["other_backend_count"], 1)

    def test_empty_null_or_unknown_backend_type_fails_closed(self):
        for bad_type in (None, "", "   ", "mysterious_worker"):
            with self.subTest(bad_type=bad_type):
                clock = _FakeClock(1000.0)
                obs = self._observer(
                    lambda _sql, _db, bt=bad_type: json.dumps([{"backend_type": bt, "count": 1}])
                )
                with self.assertRaisesRegex(ValueError, "^F02_DATABASE_SESSION_TYPE_UNKNOWN$"):
                    obs._drain_database_sessions(
                        self.db_name, 1200.0, clock=clock, sleep=clock.sleep
                    )
                self.assertEqual(obs.last_session_drain["status"], "UNKNOWN_TYPE")

    def test_sql_excludes_observer_pid_and_omits_sensitive_columns(self):
        clock = _FakeClock(1000.0)
        sqls = []

        def query(sql, db):
            sqls.append((sql, db))
            return json.dumps([])

        obs = self._observer(query)
        obs._drain_database_sessions(self.db_name, 1200.0, clock=clock, sleep=clock.sleep)
        sql, db = sqls[0]
        self.assertEqual(db, self.db_name)
        self.assertIn("pid<>pg_backend_pid()", sql.replace(" ", ""))
        self.assertIn("datname=current_database()", sql.replace(" ", ""))
        for forbidden in ("query", "usename", "client_addr", "application_name", "password"):
            self.assertNotIn(forbidden, sql.lower())

    def test_observation_query_failure_fails_closed(self):
        clock = _FakeClock(1000.0)

        def fail_query(_sql, _db):
            raise ValueError("F02_DOCKER_UNAVAILABLE")

        obs = self._observer(fail_query)
        with self.assertRaisesRegex(ValueError, "^F02_DATABASE_SESSION_OBSERVATION_FAILED$"):
            obs._drain_database_sessions(self.db_name, 1200.0, clock=clock, sleep=clock.sleep)
        self.assertEqual(obs.last_session_drain["status"], "OBSERVATION_FAILED")

    def test_outer_deadline_bounds_wait_and_never_exceeds_budget(self):
        clock = _FakeClock(1000.0)
        obs = self._observer(
            lambda _sql, _db: json.dumps([{"backend_type": "client backend", "count": 1}])
        )
        # deadline = 1042 -> reserving 40s leaves only 2s (less than 10s max!)
        with self.assertRaisesRegex(ValueError, "^F02_DATABASE_SESSION_DRAIN_TIMEOUT$"):
            obs._drain_database_sessions(self.db_name, 1042.0, clock=clock, sleep=clock.sleep)
        self.assertLessEqual(clock() - 1000.0, 2.0 + 1e-6)

    def test_full_cleanup_drains_records_exit_proof_drops_and_verifies_absence(self):
        self._write_terminal_evidence()
        clock = _FakeClock(1000.0)
        exited = {"State": {"Running": False, "Pid": 0, "ExitCode": 0,
                            "FinishedAt": "2026-12-09T03:20:01Z", "OOMKilled": False}}
        drain_seq = iter([
            json.dumps([{"backend_type": "autovacuum worker", "count": 1}]),
            json.dumps([]),
            json.dumps([]),
        ])
        sql_log = []

        def fake_query(sql, db):
            sql_log.append((sql, db))
            if "GROUP BY backend_type" in sql:
                return next(drain_seq)
            if "pg_database_size" in sql:
                return json.dumps(dict(
                    name=self.db_name, db_bytes=1024 * 1024, oid=30468,
                    owner="factor02_owner", marker=self.wave_id,
                    system_identifier=self.config["system_identifier"],
                    sessions=0, prepared_transactions=0,
                    job_status="SUCCESS", publication="PUBLISHED",
                ))
            if sql.startswith("DROP DATABASE"):
                self.assertNotIn("FORCE", sql.upper())
                self.assertEqual(db, "factor02_control_test")
                return "DROP DATABASE"
            if "SELECT count(*) FROM pg_database" in sql:
                return "0"
            raise AssertionError(f"unexpected SQL: {sql}")

        obs = self._observer(fake_query)
        obs.inspected = lambda: (exited, exited)
        base = sample()
        guard = measurement.ResourceGuard(
            "Medium", base, wave_started=900.0, arm_started=950.0,
            wave_growth_start=dict(logical=base["logical"], allocated=base["allocated"],
                                   identity=base["identity"]),
        )
        pg_cgroup = "2097152\nusage_usec 123\noom 0\noom_kill 0"

        def fake_docker(*args, **kwargs):
            if args[0] == "exec" and args[2] == "cat":
                return pg_cgroup
            if args[0] == "exec" and args[2] == "df":
                return f"Avail\n{20 * measurement.GIB}"
            raise AssertionError(f"unexpected docker call: {args}")

        with (
            patch.object(supervisor.time, "monotonic", clock),
            patch.object(supervisor.time, "sleep", clock.sleep),
            patch.object(supervisor, "host_preflight", lambda *a, **k: dict(base)),
            patch.object(supervisor, "docker", fake_docker),
        ):
            outcome = obs.cleanup(1500.0, guard)

        self.assertEqual(outcome, "CONFIRMED_OWNED_DATABASE_ABSENT")
        proof = json.loads((self.root / "arm-7.exit-proof.json").read_text(encoding="utf-8"))
        self.assertEqual(proof["database"]["sessions"], 0)
        self.assertNotIn("session_drain", proof["database"])
        self.assertEqual(proof["session_drain"]["status"], "CONFIRMED")
        self.assertEqual(proof["session_drain"]["polls"], 3)
        self.assertEqual(proof["session_drain"]["zero_confirmations"], 2)
        self.assertEqual(proof["session_drain"]["max_autovacuum_worker_count"], 1)
        self.assertEqual(sum(1 for s, _ in sql_log if s.startswith("DROP DATABASE")), 1)

    def test_cleanup_drop_failure_never_retries_and_never_uses_force(self):
        self._write_terminal_evidence()
        clock = _FakeClock(1000.0)
        exited = {"State": {"Running": False, "Pid": 0, "ExitCode": 0,
                            "FinishedAt": "2026-12-09T03:20:01Z", "OOMKilled": False}}
        drop_calls = []

        def fake_query(sql, db):
            if "GROUP BY backend_type" in sql:
                return json.dumps([])
            if "pg_database_size" in sql:
                return json.dumps(dict(
                    name=self.db_name, db_bytes=1024 * 1024, oid=30468,
                    owner="factor02_owner", marker=self.wave_id,
                    system_identifier=self.config["system_identifier"],
                    sessions=0, prepared_transactions=0,
                    job_status="SUCCESS", publication="PUBLISHED",
                ))
            if sql.startswith("DROP DATABASE"):
                drop_calls.append(sql)
                self.assertNotIn("FORCE", sql.upper())
                raise ValueError("F02_DOCKER_UNAVAILABLE")
            raise AssertionError(f"unexpected SQL: {sql}")

        obs = self._observer(fake_query)
        obs.inspected = lambda: (exited, exited)
        base = sample()
        guard = measurement.ResourceGuard(
            "Medium", base, wave_started=900.0, arm_started=950.0,
            wave_growth_start=dict(logical=base["logical"], allocated=base["allocated"],
                                   identity=base["identity"]),
        )
        pg_cgroup = "2097152\nusage_usec 123\noom 0\noom_kill 0"

        def fake_docker(*args, **kwargs):
            if args[0] == "exec" and args[2] == "cat":
                return pg_cgroup
            if args[0] == "exec" and args[2] == "df":
                return f"Avail\n{20 * measurement.GIB}"
            raise AssertionError(f"unexpected docker call: {args}")

        with (
            patch.object(supervisor.time, "monotonic", clock),
            patch.object(supervisor.time, "sleep", clock.sleep),
            patch.object(supervisor, "host_preflight", lambda *a, **k: dict(base)),
            patch.object(supervisor, "docker", fake_docker),
            self.assertRaisesRegex(ValueError, "^F02_DOCKER_UNAVAILABLE$"),
        ):
            obs.cleanup(1500.0, guard)
        self.assertEqual(len(drop_calls), 1)

    def test_cleanup_drain_timeout_prevents_drop_and_monitor_arm_retains_evidence(self):
        primary, fallback = self.root / "primary", self.root / "fallback"
        primary.mkdir()
        fallback.mkdir()
        from tests.unit.test_factor02_lease_lifecycle import _make_arm_fixture

        config, expected, _ = _make_arm_fixture(primary, fallback)
        drop_called = [False]

        class _Obs:
            def __init__(self, *args):
                self.observer_sql_calls = 3
                self.execution_expected = expected
                self.last_session_drain = None
                self.polls = 0

            def collect(self):
                self.polls += 1
                return dict(sample(), sampled=supervisor.time.monotonic())

            def cancel(self, reason):
                pass

            def stop(self, reason):
                return True

            def finished(self):
                return self.polls >= 1

            def cleanup(self, deadline, guard):
                self.last_session_drain = dict(
                    status="TIMEOUT", polls=40, elapsed_seconds=10.0,
                    total_sessions=1, client_backend_count=0,
                    autovacuum_worker_count=1, other_backend_count=0,
                    zero_confirmations=0,
                )
                raise ValueError("F02_DATABASE_SESSION_DRAIN_TIMEOUT")

        with (
            patch.object(supervisor, "verify_wave_inventory", lambda *a: None),
            patch.object(supervisor, "LiveObservation", _Obs),
            patch.object(supervisor.time, "sleep", lambda _: None),
        ):
            result = supervisor.monitor(config, primary, fallback, primary / "supervisor-1.json")

        self.assertFalse(drop_called[0])
        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertEqual(result["cleanup"], "RETAINED")
        self.assertEqual(result["lease_revocation"], "CONFIRMED")
        self.assertEqual(
            result["cleanup_failure"]["error_code"], "F02_DATABASE_SESSION_DRAIN_TIMEOUT"
        )
        self.assertEqual(result["session_drain"]["autovacuum_worker_count"], 1)
        self.assertTrue((primary / "wave.blocked.json").is_file())
        self.assertTrue((primary / "supervisor-1.json").is_file())
        self.assertEqual(runtime.BUSINESS_SHA, measurement.BASE)

    def test_drain_fails_immediately_when_already_past_deadline_before_query(self):
        clock = _FakeClock(1000.0)
        calls = []

        def query(sql, db):
            calls.append((sql, db))
            return json.dumps([])

        obs = self._observer(query)
        # deadline - 40 == 1000.0 == started -> zero remaining budget before query
        with self.assertRaisesRegex(ValueError, "^F02_DATABASE_SESSION_DRAIN_TIMEOUT$"):
            obs._drain_database_sessions(self.db_name, 1040.0, clock=clock, sleep=clock.sleep)
        self.assertEqual(len(calls), 0)
        self.assertEqual(obs.last_session_drain["status"], "TIMEOUT")

    def test_drain_query_crossing_deadline_returns_timeout_not_confirmed(self):
        clock = _FakeClock(1000.0)

        def slow_zero_query(_sql, _db):
            clock.now += 10.2  # crosses 1010.0 during the query
            return json.dumps([])

        obs = self._observer(slow_zero_query)
        with self.assertRaisesRegex(ValueError, "^F02_DATABASE_SESSION_DRAIN_TIMEOUT$"):
            obs._drain_database_sessions(self.db_name, 1200.0, clock=clock, sleep=clock.sleep)
        self.assertEqual(obs.last_session_drain["status"], "TIMEOUT")
        self.assertEqual(obs.last_session_drain["zero_confirmations"], 0)

    def test_drain_second_zero_confirmation_crossing_deadline_never_confirms(self):
        clock = _FakeClock(1000.0)
        call_num = [0]

        def query(_sql, _db):
            call_num[0] += 1
            if call_num[0] == 1:
                clock.now = 1009.5
                return json.dumps([])
            # Second zero confirmation finishes at 1010.05 > 1010.0
            clock.now = 1010.05
            return json.dumps([])

        obs = self._observer(query)
        with self.assertRaisesRegex(ValueError, "^F02_DATABASE_SESSION_DRAIN_TIMEOUT$"):
            obs._drain_database_sessions(self.db_name, 1200.0, clock=clock, sleep=clock.sleep)
        self.assertEqual(call_num[0], 2)
        self.assertEqual(obs.last_session_drain["status"], "TIMEOUT")

    def test_drain_binds_docker_deadline_to_stricter_budget_and_restores_context(self):
        clock = _FakeClock(1000.0)
        observed_deadlines = []

        def query(_sql, _db):
            observed_deadlines.append(supervisor.DOCKER_DEADLINE.get())
            return json.dumps([])

        obs = self._observer(query)
        # Outer DOCKER_DEADLINE looser (5000.0) -> capped to drain_deadline (1010.0)
        tok = supervisor.DOCKER_DEADLINE.set(5000.0)
        try:
            drain = obs._drain_database_sessions(
                self.db_name, 1200.0, clock=clock, sleep=clock.sleep
            )
            self.assertEqual(drain["status"], "CONFIRMED")
            self.assertEqual(observed_deadlines, [1010.0, 1010.0])
            self.assertEqual(supervisor.DOCKER_DEADLINE.get(), 5000.0)
        finally:
            supervisor.DOCKER_DEADLINE.reset(tok)

        # Outer DOCKER_DEADLINE tighter (1003.0) -> takes tighter 1003.0 and restores on error
        observed_deadlines.clear()
        clock2 = _FakeClock(1000.0)
        obs2 = self._observer(
            lambda _s, _d: (
                observed_deadlines.append(supervisor.DOCKER_DEADLINE.get()),
                json.dumps([{"backend_type": "client backend", "count": 1}]),
            )[1]
        )
        tok2 = supervisor.DOCKER_DEADLINE.set(1003.0)
        try:
            with self.assertRaisesRegex(ValueError, "^F02_DATABASE_SESSION_DRAIN_TIMEOUT$"):
                obs2._drain_database_sessions(
                    self.db_name, 1200.0, clock=clock2, sleep=clock2.sleep
                )
            self.assertTrue(all(d == 1003.0 for d in observed_deadlines))
            self.assertLessEqual(clock2() - 1000.0, 3.0 + 1e-6)
            self.assertEqual(supervisor.DOCKER_DEADLINE.get(), 1003.0)
        finally:
            supervisor.DOCKER_DEADLINE.reset(tok2)

    def test_drain_query_timeout_preserves_docker_diagnostic_and_restores_context(self):
        clock = _FakeClock(1000.0)
        diag = dict(
            failure_stage="CLEANUP", docker_operation="exec_psql", target_role="PG",
            return_code=None, elapsed_ms=1000.0, timeout_ms=1000.0,
            stdout_bytes=0, stderr_bytes=0, stderr_sha256=None, stderr_class="TIMEOUT",
        )

        def timeout_query(_sql, _db):
            err = subprocess.TimeoutExpired("docker", 1.0)
            err.factor02_docker_diagnostic = diag
            raise err

        obs = self._observer(timeout_query)
        self.assertIsNone(supervisor.DOCKER_DEADLINE.get())
        with self.assertRaises(ValueError) as ctx:
            obs._drain_database_sessions(self.db_name, 1200.0, clock=clock, sleep=clock.sleep)
        self.assertEqual(ctx.exception.args, ("F02_DATABASE_SESSION_DRAIN_TIMEOUT",))
        self.assertEqual(getattr(ctx.exception, "factor02_docker_diagnostic", None), diag)
        self.assertEqual(obs.last_session_drain["status"], "TIMEOUT")
        self.assertIsNone(supervisor.DOCKER_DEADLINE.get())

    def test_drain_observation_failure_preserves_original_failure_even_past_deadline(self):
        clock = _FakeClock(1000.0)
        diag = dict(
            failure_stage="CLEANUP", docker_operation="exec_psql", target_role="PG",
            return_code=2, elapsed_ms=50.0, timeout_ms=5000.0,
            stdout_bytes=0, stderr_bytes=12, stderr_sha256="a" * 64,
            stderr_class="CONTAINER_NOT_RUNNING",
        )

        def fail_query(_sql, _db):
            clock.now += 11.0
            err = ValueError("F02_DOCKER_UNAVAILABLE")
            err.factor02_docker_diagnostic = diag
            raise err

        obs = self._observer(fail_query)
        with self.assertRaises(ValueError) as ctx:
            obs._drain_database_sessions(self.db_name, 1200.0, clock=clock, sleep=clock.sleep)
        self.assertEqual(ctx.exception.args, ("F02_DATABASE_SESSION_OBSERVATION_FAILED",))
        self.assertEqual(getattr(ctx.exception, "factor02_docker_diagnostic", None), diag)
        self.assertEqual(obs.last_session_drain["status"], "OBSERVATION_FAILED")

    def test_drain_f02_deadline_from_docker_maps_to_drain_timeout_and_restores_context(self):
        clock = _FakeClock(1000.0)
        obs = self._observer(lambda _sql, _db: (_ for _ in ()).throw(ValueError("F02_DEADLINE")))
        tok = supervisor.DOCKER_DEADLINE.set(4200.0)
        try:
            with self.assertRaisesRegex(ValueError, "^F02_DATABASE_SESSION_DRAIN_TIMEOUT$"):
                obs._drain_database_sessions(self.db_name, 1200.0, clock=clock, sleep=clock.sleep)
            self.assertEqual(obs.last_session_drain["status"], "TIMEOUT")
            self.assertEqual(supervisor.DOCKER_DEADLINE.get(), 4200.0)
        finally:
            supervisor.DOCKER_DEADLINE.reset(tok)


if __name__ == "__main__":
    unittest.main()
