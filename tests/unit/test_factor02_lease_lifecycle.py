"""Targeted regression tests for FACTOR-02 Lease lifecycle and monitor_arm exit safety."""

import json
import os
import tempfile
import threading
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from scripts import factor02_measurement as measurement
from scripts import factor02_runtime_contract as runtime
from scripts import factor02_supervisor as supervisor
from tests.unit.test_factor02_wave_launcher import sample


class _TransientPermissionError(PermissionError):
    def __init__(self, winerror=5):
        super().__init__(13, "sharing violation")
        self.winerror = winerror


def _make_arm_fixture(primary, fallback, *, run_id=None, wave_id=None):
    run_id = run_id or str(uuid4())
    wave_id = wave_id or str(uuid4())
    now_mono = time.monotonic()
    now_epoch = time.time()
    base = sample()
    wave = dict(
        started_monotonic=now_mono - 10,
        started_epoch=now_epoch - 10,
        logical=base["logical"],
        allocated=base["allocated"],
        identity=base["identity"],
    )
    supervisor.write_new(primary / "wave.json", wave)
    arm_started = now_mono - 2
    arm_end = arm_started + 1800
    hard_deadline = wave["started_epoch"] + arm_end - wave["started_monotonic"] - 1
    config = dict(
        arm_index=1,
        scale="Smoke",
        run_id=run_id,
        wave_id=wave_id,
        harness_sha="1" * 40,
        app_id="2" * 64,
        pg_id="3" * 64,
        app_image=runtime.CANDIDATE_POLICY["APP"],
        pg_image=runtime.CANDIDATE_POLICY["PG"],
        lease_name="lease-1.json",
        arm_started_monotonic=arm_started,
        arm_deadline_monotonic=arm_end,
        hard_deadline_epoch=hard_deadline,
    )
    expected = SimpleNamespace(
        values=lambda: dict(
            run_id=run_id,
            wave_id=wave_id,
            business_sha=runtime.BUSINESS_SHA,
            harness_sha=config["harness_sha"],
            app_id=config["app_id"],
            pg_id=config["pg_id"],
            app_image=config["app_image"],
            pg_image=config["pg_image"],
            policy_sha256=runtime.policy_identity(),
            execution_config_sha256="6" * 64,
            marker=wave_id,
            system_identifier="123456789",
            hard_deadline_epoch=hard_deadline,
        )
    )
    return config, expected, arm_end


class LeaseLifecycleRegressionTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.default_hard = time.time() + 600

    def _lease(self, *, state="ADMITTED", run_id=None, observed=None, hard=None):
        now = time.time()
        return dict(
            state=state,
            run_id=run_id or str(uuid4()),
            observed_epoch=now if observed is None else observed,
            hard_deadline_epoch=self.default_hard if hard is None else hard,
        )

    def test_first_create_continuous_updates_and_revocation(self):
        path = self.root / "lease-1.json"
        run_id = str(uuid4())
        for idx in range(4):
            payload = self._lease(run_id=run_id, observed=time.time() + idx * 0.001)
            supervisor.renew_lease(path, payload)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), payload)
            self.assertFalse(path.with_suffix(".pending").exists())
        revoked = self._lease(state="REVOKED", run_id=run_id)
        supervisor.renew_lease(path, revoked)
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["state"], "REVOKED")
        self.assertFalse(path.with_suffix(".pending").exists())

    def test_pending_write_failure_preserves_first_error_and_cleans_owned_pending(self):
        path = self.root / "lease-1.json"
        orig_open = Path.open

        class _PartialWriter:
            def __init__(self, stream):
                self._stream = stream

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return self._stream.__exit__(*args)

            def write(self, data):
                self._stream.write(data[:12])
                raise OSError("simulated partial write")

        def failing_open(p, mode="r", *args, **kwargs):
            handle = orig_open(p, mode, *args, **kwargs)
            if p.name.endswith(".pending") and mode == "xb":
                return _PartialWriter(handle)
            return handle

        with patch.object(Path, "open", failing_open):
            with self.assertRaises(OSError):
                supervisor.renew_lease(path, self._lease())
        self.assertFalse(path.exists())
        self.assertFalse(path.with_suffix(".pending").exists())

    def test_fsync_failure_never_publishes_half_written_lease_or_leaves_pending(self):
        path = self.root / "lease-1.json"
        with patch.object(measurement.os, "fsync", side_effect=OSError("fsync failed")):
            with self.assertRaises(OSError):
                supervisor.renew_lease(path, self._lease())
        self.assertFalse(path.exists())
        self.assertFalse(path.with_suffix(".pending").exists())

    def test_os_replace_failure_does_not_report_success_and_allows_subsequent_revocation(self):
        path = self.root / "lease-1.json"
        run_id = str(uuid4())
        initial = self._lease(run_id=run_id)
        supervisor.renew_lease(path, initial)
        with patch.object(supervisor.os, "replace", side_effect=OSError("replace failed")):
            with self.assertRaises(OSError):
                supervisor.renew_lease(path, self._lease(run_id=run_id))
        self.assertFalse(path.with_suffix(".pending").exists())
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), initial)
        supervisor.renew_lease(path, self._lease(state="REVOKED", run_id=run_id))
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["state"], "REVOKED")

    def test_post_replace_confirmation_failure_raises_unconfirmed(self):
        path = self.root / "lease-1.json"
        orig_read_bytes = Path.read_bytes

        def corrupt_read(p):
            if p == path:
                return b'{"state":"CORRUPT"}'
            return orig_read_bytes(p)

        with patch.object(Path, "read_bytes", corrupt_read):
            with self.assertRaisesRegex(ValueError, "F02_LEASE_CONFIRM_FAILED"):
                supervisor.renew_lease(path, self._lease())

    def test_owned_stuck_pending_is_handled_safely_on_next_update(self):
        path = self.root / "lease-1.json"
        pending = path.with_suffix(".pending")
        run_id = str(uuid4())
        supervisor.renew_lease(path, self._lease(run_id=run_id))
        owned = {}
        token = supervisor.OWNED_LEASE_PENDING.set(owned)
        try:
            orig_unlink = Path.unlink
            fail_once = [True]

            def flaky_unlink(p, *args, **kwargs):
                if p == pending and fail_once[0]:
                    fail_once[0] = False
                    raise OSError("temporary unlink failure")
                return orig_unlink(p, *args, **kwargs)

            with (
                patch.object(supervisor.os, "replace", side_effect=OSError("replace fail")),
                patch.object(Path, "unlink", flaky_unlink),
            ):
                with self.assertRaises(OSError):
                    supervisor.renew_lease(path, self._lease(run_id=run_id))
            self.assertTrue(pending.exists())
            self.assertIn(pending, owned)
            supervisor.renew_lease(path, self._lease(state="REVOKED", run_id=run_id))
            self.assertFalse(pending.exists())
            self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["state"], "REVOKED")
        finally:
            supervisor.OWNED_LEASE_PENDING.reset(token)

    def test_unknown_pending_file_is_rejected_without_overwrite_or_delete(self):
        path = self.root / "lease-1.json"
        pending = path.with_suffix(".pending")
        unknown_bytes = b'{"state":"UNKNOWN_FOREIGN"}'
        pending.write_bytes(unknown_bytes)
        with self.assertRaisesRegex(ValueError, "F02_LEASE_PENDING_UNKNOWN"):
            supervisor.renew_lease(path, self._lease())
        self.assertEqual(pending.read_bytes(), unknown_bytes)
        self.assertFalse(path.exists())

    def test_directory_or_file_identity_change_rejects_and_never_unlinks_foreign_dir(self):
        path = self.root / "lease-1.json"
        pending = path.with_suffix(".pending")
        calls = [0]

        def failing_guard(p):
            calls[0] += 1
            if calls[0] >= 3:
                raise ValueError("F02_OUTPUT_IDENTITY")

        token = supervisor.OUTPUT_GUARD.set(failing_guard)
        try:
            with self.assertRaisesRegex(ValueError, "F02_OUTPUT_IDENTITY"):
                supervisor.renew_lease(path, self._lease())
        finally:
            supervisor.OUTPUT_GUARD.reset(token)
        # Guard failed during cleanup too, so cleanup did not touch untrusted dir
        self.assertFalse(path.exists())
        self.assertTrue(pending.exists())

    def test_concurrent_lease_readers_only_observe_complete_formal_json(self):
        path = self.root / "lease-1.json"
        run_id = str(uuid4())
        supervisor.renew_lease(path, self._lease(run_id=run_id))
        stop = threading.Event()
        errors = []
        reads = [0]

        def reader():
            while not stop.is_set():
                try:
                    raw = path.read_bytes()
                except PermissionError:
                    if os.name != "nt":
                        errors.append("unexpected PermissionError on non-Windows")
                    time.sleep(0.005)
                    continue
                except Exception as exc:
                    errors.append(f"{type(exc).__name__}: {exc}")
                    time.sleep(0.005)
                    continue
                try:
                    parsed = json.loads(raw.decode("utf-8"))
                    if parsed.get("run_id") != run_id or parsed.get("state") not in {
                        "ADMITTED",
                        "REVOKED",
                    }:
                        errors.append("invalid payload")
                    reads[0] += 1
                except Exception as exc:
                    errors.append(f"{type(exc).__name__}: {exc}")
                time.sleep(0.005)

        worker = threading.Thread(target=reader, daemon=True)
        worker.start()
        try:
            for _ in range(15):
                supervisor.renew_lease(path, self._lease(run_id=run_id))
            supervisor.renew_lease(path, self._lease(state="REVOKED", run_id=run_id))
        finally:
            stop.set()
            worker.join(timeout=2)
        self.assertEqual(errors, [])
        self.assertGreater(reads[0], 0)
        self.assertFalse(path.with_suffix(".pending").exists())

    def test_transient_windows_sharing_conflict_retries_boundedly_and_succeeds(self):
        path = self.root / "lease-1.json"
        run_id = str(uuid4())
        supervisor.renew_lease(path, self._lease(run_id=run_id))
        real_replace = os.replace
        attempts = [0]

        def flaky_replace(src, dst):
            attempts[0] += 1
            if attempts[0] <= 2:
                raise _TransientPermissionError(winerror=32 if attempts[0] == 1 else 5)
            return real_replace(src, dst)

        updated = self._lease(run_id=run_id)
        with (
            patch.object(supervisor.os, "replace", flaky_replace),
            patch.object(supervisor.time, "sleep", lambda _: None),
        ):
            supervisor.renew_lease(path, updated)
        self.assertEqual(attempts[0], 3)
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), updated)
        self.assertFalse(path.with_suffix(".pending").exists())

    def test_persistent_sharing_conflict_stops_cleanly_and_cleans_pending(self):
        path = self.root / "lease-1.json"
        run_id = str(uuid4())
        supervisor.renew_lease(path, self._lease(run_id=run_id))
        attempts = [0]

        def always_locked(src, dst):
            attempts[0] += 1
            raise _TransientPermissionError(winerror=5)

        with (
            patch.object(supervisor.os, "replace", always_locked),
            patch.object(supervisor.time, "sleep", lambda _: None),
        ):
            with self.assertRaises(PermissionError):
                supervisor.renew_lease(path, self._lease(run_id=run_id))
        self.assertEqual(attempts[0], 7)  # 1 initial + 6 bounded retries
        self.assertFalse(path.with_suffix(".pending").exists())

    def test_transient_retry_respects_user_cancel_and_staleness_guards(self):
        path = self.root / "lease-1.json"
        run_id = str(uuid4())
        supervisor.renew_lease(path, self._lease(run_id=run_id))
        (self.root / "cancel.request").write_text("cancel", encoding="utf-8")
        with (
            patch.object(supervisor.os, "replace", side_effect=_TransientPermissionError(5)),
            patch.object(supervisor.time, "sleep", lambda _: None),
        ):
            with self.assertRaisesRegex(ValueError, "F02_USER_CANCEL"):
                supervisor.renew_lease(path, self._lease(run_id=run_id))
        self.assertFalse(path.with_suffix(".pending").exists())

        (self.root / "cancel.request").unlink()
        stale = self._lease(run_id=run_id, observed=time.time() - 6.0)
        with (
            patch.object(supervisor.os, "replace", side_effect=_TransientPermissionError(5)),
            patch.object(supervisor.time, "sleep", lambda _: None),
        ):
            with self.assertRaisesRegex(ValueError, "F02_SAMPLE_STALE"):
                supervisor.renew_lease(path, stale)
        self.assertFalse(path.with_suffix(".pending").exists())

    def test_expired_lease_rejected_by_executor_and_revoked_lease_cannot_renew(self):
        path = self.root / "lease-1.json"
        run_id = str(uuid4())
        wave_id = str(uuid4())
        now = time.time()
        expected = runtime.validate_identity(
            dict(
                wave_id=wave_id,
                run_id=run_id,
                business_sha=runtime.BUSINESS_SHA,
                harness_sha="1" * 40,
                app_id="2" * 64,
                pg_id="3" * 64,
                app_image=runtime.CANDIDATE_POLICY["APP"],
                pg_image=runtime.CANDIDATE_POLICY["PG"],
                policy_sha256=runtime.policy_identity(),
                execution_config_sha256="6" * 64,
                marker=wave_id,
                system_identifier="123456789",
                hard_deadline_epoch=now + 600,
            )
        )
        expired_payload = dict(expected.values(), state="ADMITTED", observed_epoch=now - 11.0)
        supervisor.renew_lease(path, expired_payload)
        with self.assertRaisesRegex(ValueError, "F02_SUPERVISOR_STALE"):
            measurement.verify_lease(path, run_id, expected=expected, now=lambda: now)

        revoked_payload = dict(expected.values(), state="REVOKED", observed_epoch=now)
        supervisor.renew_lease(path, revoked_payload)
        with self.assertRaisesRegex(ValueError, "F02_LEASE_REVOKED"):
            supervisor.renew_lease(
                path, dict(expected.values(), state="ADMITTED", observed_epoch=now)
            )

    def test_monitor_arm_revocation_failure_still_persists_receipt_and_blocks_wave(self):
        primary, fallback = self.root / "primary", self.root / "fallback"
        primary.mkdir()
        fallback.mkdir()
        config, expected, _ = _make_arm_fixture(primary, fallback)

        class _Obs:
            def __init__(self, *args):
                self.observer_sql_calls = 0
                self.execution_expected = expected
                self.polls = 0

            def collect(self):
                self.polls += 1
                return dict(sample(), sampled=time.monotonic())

            def cancel(self, reason):
                pass

            def stop(self, reason):
                return True

            def finished(self):
                return self.polls >= 2

            def cleanup(self, deadline, guard):
                raise AssertionError("cleanup must never run when lease revocation is unconfirmed")

        orig_renew = supervisor.renew_lease

        def fail_revoke(p, value):
            if value.get("state") == "REVOKED":
                raise OSError("disk read-only during revoke")
            return orig_renew(p, value)

        with (
            patch.object(supervisor, "verify_wave_inventory", lambda *a: None),
            patch.object(supervisor, "LiveObservation", _Obs),
            patch.object(supervisor, "renew_lease", fail_revoke),
            patch.object(supervisor.time, "sleep", lambda _: None),
        ):
            result = supervisor.monitor(config, primary, fallback, primary / "supervisor-1.json")

        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertEqual(result["cleanup"], "RETAINED")
        self.assertEqual(result["lease_revocation"], "UNCONFIRMED")
        self.assertEqual(result["reason"], "F02_LEASE_REVOCATION_FAILED")
        self.assertNotEqual(result.get("receipt_persistence"), "UNCONFIRMED")
        self.assertNotEqual(result.get("wave_closure"), "UNCONFIRMED")
        self.assertEqual(
            json.loads((primary / "supervisor-1.json").read_text(encoding="utf-8")), result
        )
        self.assertEqual(
            json.loads((primary / "wave.blocked.json").read_text(encoding="utf-8")), result
        )
        # Closed wave cannot restart
        with self.assertRaisesRegex(ValueError, "F02_WAVE_BLOCKED"):
            supervisor.monitor(config, primary, fallback, primary / "supervisor-1.json")

    def test_primary_error_preserved_when_revocation_and_cleanup_also_fail(self):
        primary, fallback = self.root / "primary", self.root / "fallback"
        primary.mkdir()
        fallback.mkdir()
        config, expected, _ = _make_arm_fixture(primary, fallback)

        class _Obs:
            def __init__(self, *args):
                self.observer_sql_calls = 0
                self.execution_expected = expected

            def collect(self):
                return dict(sample(), sampled=time.monotonic())

            def cancel(self, reason):
                raise OSError("cancel failed")

            def stop(self, reason):
                raise OSError("stop failed")

            def finished(self):
                return False

        orig_replace = os.replace
        calls = [0]

        def replace_fail_after_first(src, dst):
            calls[0] += 1
            if calls[0] == 1:
                return orig_replace(src, dst)
            raise OSError("persistent replace failure")

        orig_unlink = Path.unlink

        def unlink_fail(p, *args, **kwargs):
            if p.name.endswith(".pending"):
                raise OSError("unlink also fails")
            return orig_unlink(p, *args, **kwargs)

        with (
            patch.object(supervisor, "verify_wave_inventory", lambda *a: None),
            patch.object(supervisor, "LiveObservation", _Obs),
            patch.object(supervisor.os, "replace", replace_fail_after_first),
            patch.object(Path, "unlink", unlink_fail),
            patch.object(supervisor.time, "sleep", lambda _: None),
        ):
            result = supervisor.monitor(config, primary, fallback, primary / "supervisor-1.json")

        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertEqual(result["cleanup"], "RETAINED")
        self.assertEqual(result["reason"], "F02_OBSERVATION_FAILED")
        self.assertEqual(result["primary_failure"]["error_class"], "OSError")
        self.assertEqual(result["primary_failure"]["failure_stage"], "INITIAL_LEASE")
        self.assertEqual(result["lease_revocation"], "UNCONFIRMED")
        self.assertFalse(result["forced_stop_observed"])
        self.assertTrue((primary / "supervisor-1.json").is_file())
        self.assertTrue((primary / "wave.blocked.json").is_file())

    def test_receipt_persistence_falls_back_or_marks_unconfirmed_without_skipping_wave_block(self):
        primary, fallback = self.root / "primary", self.root / "fallback"
        primary.mkdir()
        fallback.mkdir()
        config, expected, _ = _make_arm_fixture(primary, fallback)

        class _Obs:
            def __init__(self, *args):
                self.observer_sql_calls = 0
                self.execution_expected = expected
                self.polls = 0

            def collect(self):
                self.polls += 1
                if self.polls >= 2:
                    raise ValueError("F02_HOST_RAM")
                return dict(sample(), sampled=time.monotonic())

            def cancel(self, reason):
                pass

            def stop(self, reason):
                return True

            def finished(self):
                return False

        orig_persist = supervisor.persist_result

        def fail_supervisor_receipt(out, fb, value, *, writer=None):
            if Path(out).name == "supervisor-1.json":
                raise OSError("both primary and fallback failed")
            return orig_persist(out, fb, value, writer=writer)

        with (
            patch.object(supervisor, "verify_wave_inventory", lambda *a: None),
            patch.object(supervisor, "LiveObservation", _Obs),
            patch.object(supervisor, "persist_result", fail_supervisor_receipt),
            patch.object(supervisor.time, "sleep", lambda _: None),
        ):
            result = supervisor.monitor(config, primary, fallback, primary / "supervisor-1.json")

        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertEqual(result["reason"], "F02_HOST_RAM")
        self.assertEqual(result["lease_revocation"], "CONFIRMED")
        self.assertEqual(result["receipt_persistence"], "UNCONFIRMED")
        self.assertNotEqual(result.get("wave_closure"), "UNCONFIRMED")
        self.assertTrue((primary / "wave.blocked.json").is_file())


class LeaseCrossRunIdentityRegressionTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.default_hard = time.time() + 600

    def _full_lease(self, *, state="ADMITTED", run_id=None, wave_id=None, app_id=None):
        now = time.time()
        return dict(
            state=state,
            run_id=run_id or str(uuid4()),
            wave_id=wave_id or str(uuid4()),
            business_sha=runtime.BUSINESS_SHA,
            harness_sha="1" * 40,
            app_id=app_id or ("2" * 64),
            pg_id="3" * 64,
            app_image=runtime.CANDIDATE_POLICY["APP"],
            pg_image=runtime.CANDIDATE_POLICY["PG"],
            policy_sha256=runtime.policy_identity(),
            execution_config_sha256="6" * 64,
            marker=wave_id or str(uuid4()),
            system_identifier="123456789",
            hard_deadline_epoch=self.default_hard,
            observed_epoch=now,
        )

    def test_same_run_admitted_to_revoked_and_idempotent_revocation(self):
        path = self.root / "lease-1.json"
        run_a, wave_a = str(uuid4()), str(uuid4())
        initial = self._full_lease(state="ADMITTED", run_id=run_a, wave_id=wave_a)
        supervisor.renew_lease(path, initial)
        revoked = dict(initial, state="REVOKED", observed_epoch=time.time())
        supervisor.renew_lease(path, revoked)
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["state"], "REVOKED")
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["run_id"], run_a)
        # Same-run idempotent revocation with full matching identity succeeds
        supervisor.renew_lease(path, dict(revoked, observed_epoch=time.time()))
        final = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(final["state"], "REVOKED")
        self.assertEqual(final["run_id"], run_a)
        self.assertEqual(final["wave_id"], wave_a)
        self.assertFalse(path.with_suffix(".pending").exists())

        # Both sides omitting optional identity fields stays compatible
        minimal_path = self.root / "lease-minimal.json"
        supervisor.renew_lease(minimal_path, {"state": "REVOKED", "run_id": run_a})
        supervisor.renew_lease(minimal_path, {"state": "REVOKED", "run_id": run_a})
        self.assertEqual(
            json.loads(minimal_path.read_text(encoding="utf-8")),
            {"state": "REVOKED", "run_id": run_a},
        )

    def test_revoked_missing_or_extra_identity_field_is_rejected(self):
        path = self.root / "lease-sym.json"
        run_a, wave_a = str(uuid4()), str(uuid4())
        full = self._full_lease(state="ADMITTED", run_id=run_a, wave_id=wave_a)
        supervisor.renew_lease(path, full)
        raw_full = path.read_bytes()

        # Revocation missing bound identity fields (e.g., stripped to state+run_id) rejected
        with self.assertRaisesRegex(ValueError, "^F02_EXECUTION_IDENTITY_CHANGED$"):
            supervisor.renew_lease(path, {"state": "REVOKED", "run_id": run_a})
        self.assertEqual(path.read_bytes(), raw_full)

        # Revocation dropping a single identity field (wave_id) rejected
        dropped_wave = dict(full, state="REVOKED")
        dropped_wave.pop("wave_id")
        with self.assertRaisesRegex(ValueError, "^F02_EXECUTION_IDENTITY_CHANGED$"):
            supervisor.renew_lease(path, dropped_wave)
        self.assertEqual(path.read_bytes(), raw_full)

        # Revocation adding an identity field absent from existing minimal lease rejected
        minimal_path = self.root / "lease-min-extra.json"
        supervisor.renew_lease(minimal_path, {"state": "REVOKED", "run_id": run_a})
        raw_min = minimal_path.read_bytes()
        with self.assertRaisesRegex(ValueError, "^F02_EXECUTION_IDENTITY_CHANGED$"):
            supervisor.renew_lease(
                minimal_path, {"state": "REVOKED", "run_id": run_a, "wave_id": wave_a}
            )
        self.assertEqual(minimal_path.read_bytes(), raw_min)

    def test_cross_run_revocation_on_admitted_and_revoked_rejected_preserving_original(self):
        run_a, run_b = str(uuid4()), str(uuid4())
        wave_a = str(uuid4())
        # Case 1: run-A ADMITTED -> run-B REVOKED rejected
        path1 = self.root / "lease-1.json"
        admitted_a = self._full_lease(state="ADMITTED", run_id=run_a, wave_id=wave_a)
        supervisor.renew_lease(path1, admitted_a)
        raw1 = path1.read_bytes()
        with self.assertRaisesRegex(ValueError, "^F02_EXECUTION_IDENTITY_CHANGED$"):
            supervisor.renew_lease(path1, {"state": "REVOKED", "run_id": run_b})
        self.assertEqual(path1.read_bytes(), raw1)
        self.assertFalse(path1.with_suffix(".pending").exists())

        # Case 2: run-A REVOKED -> run-B REVOKED rejected
        revoked_a = dict(admitted_a, state="REVOKED", observed_epoch=time.time())
        supervisor.renew_lease(path1, revoked_a)
        raw_rev = path1.read_bytes()
        with self.assertRaisesRegex(ValueError, "^F02_EXECUTION_IDENTITY_CHANGED$"):
            supervisor.renew_lease(path1, {"state": "REVOKED", "run_id": run_b})
        self.assertEqual(path1.read_bytes(), raw_rev)
        self.assertFalse(path1.with_suffix(".pending").exists())

        # Case 3: run-A REVOKED -> run-B ADMITTED rejected
        with self.assertRaisesRegex(ValueError, "^F02_EXECUTION_IDENTITY_CHANGED$"):
            supervisor.renew_lease(
                path1, self._full_lease(state="ADMITTED", run_id=run_b, wave_id=wave_a)
            )
        self.assertEqual(path1.read_bytes(), raw_rev)

        # Case 4: run-A REVOKED -> run-A ADMITTED rejected
        with self.assertRaisesRegex(ValueError, "^F02_LEASE_REVOKED$"):
            supervisor.renew_lease(path1, dict(admitted_a, observed_epoch=time.time()))
        self.assertEqual(path1.read_bytes(), raw_rev)
        self.assertFalse(path1.with_suffix(".pending").exists())

    def test_unknown_run_id_and_identity_field_mismatch_rejected(self):
        path = self.root / "lease-2.json"
        run_a, wave_a = str(uuid4()), str(uuid4())
        admitted = self._full_lease(state="ADMITTED", run_id=run_a, wave_id=wave_a)
        supervisor.renew_lease(path, admitted)
        original_bytes = path.read_bytes()

        for bad_payload in (
            {"state": "REVOKED"},
            {"state": "REVOKED", "run_id": ""},
            {"state": "REVOKED", "run_id": None},
            {"state": "ADMITTED", "run_id": ""},
            dict(admitted, wave_id=str(uuid4())),
            dict(admitted, app_id="9" * 64),
            dict(admitted, state="REVOKED", wave_id=str(uuid4())),
            dict(admitted, state="REVOKED", pg_id="8" * 64),
        ):
            with self.subTest(bad_payload=bad_payload):
                with self.assertRaisesRegex(ValueError, "^F02_EXECUTION_IDENTITY_CHANGED$"):
                    supervisor.renew_lease(path, bad_payload)
                self.assertEqual(path.read_bytes(), original_bytes)
                self.assertFalse(path.with_suffix(".pending").exists())

    def test_unknown_or_corrupt_existing_lease_file_preserved_on_revocation(self):
        run_a = str(uuid4())
        for idx, raw in enumerate((
            b'{"unexpected": true}',
            b'{"state": "UNKNOWN", "run_id": "' + run_a.encode() + b'"}',
            b"{not-valid-json",
            b'["not-a-dict"]',
        )):
            path = self.root / f"lease-{idx + 3}.json"
            path.write_bytes(raw)
            with self.subTest(idx=idx):
                with self.assertRaises(ValueError):
                    supervisor.renew_lease(path, {"state": "REVOKED", "run_id": run_a})
                self.assertEqual(path.read_bytes(), raw)
                self.assertFalse(path.with_suffix(".pending").exists())

    def test_monitor_arm_revocation_identity_mismatch_marks_unconfirmed(self):
        primary, fallback = self.root / "primary", self.root / "fallback"
        primary.mkdir()
        fallback.mkdir()
        config, expected, _ = _make_arm_fixture(primary, fallback)
        other_run = str(uuid4())
        # Pre-existing lease owned by another run_id -> monitor_arm initial admission
        # fails AND revocation MUST NOT overwrite other_run's lease or report CONFIRMED.
        lease_path = primary / "lease-1.json"
        other_payload = self._full_lease(state="ADMITTED", run_id=other_run)
        supervisor.renew_lease(lease_path, other_payload)
        raw_other = lease_path.read_bytes()

        class _Obs:
            def __init__(self, *args):
                self.observer_sql_calls = 0
                self.execution_expected = expected

            def collect(self):
                return dict(sample(), sampled=time.monotonic())

        with (
            patch.object(supervisor, "verify_wave_inventory", lambda *a: None),
            patch.object(supervisor, "LiveObservation", _Obs),
        ):
            result = supervisor.monitor(config, primary, fallback, primary / "supervisor-1.json")

        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertEqual(result["lease_revocation"], "UNCONFIRMED")
        self.assertEqual(lease_path.read_bytes(), raw_other)
        self.assertFalse(lease_path.with_suffix(".pending").exists())

    def test_concurrent_different_runs_cannot_overwrite_winner_identity(self):
        path = self.root / "lease-9.json"
        run_a, run_b = str(uuid4()), str(uuid4())
        wave_a, wave_b = str(uuid4()), str(uuid4())
        barrier = threading.Barrier(2)
        outcomes = {}

        def worker(name, run_id, wave_id):
            barrier.wait()
            ok = 0
            rejected = 0
            for idx in range(25):
                state = "ADMITTED" if idx % 2 == 0 else "REVOKED"
                payload = self._full_lease(state=state, run_id=run_id, wave_id=wave_id)
                try:
                    supervisor.renew_lease(path, payload)
                    ok += 1
                except (ValueError, OSError):
                    rejected += 1
            outcomes[name] = (ok, rejected)

        t1 = threading.Thread(target=worker, args=("A", run_a, wave_a))
        t2 = threading.Thread(target=worker, args=("B", run_b, wave_b))
        t1.start()
        t2.start()
        t1.join(timeout=15)
        t2.join(timeout=15)

        self.assertTrue(path.is_file())
        final = json.loads(path.read_text(encoding="utf-8"))
        self.assertIn(final["run_id"], {run_a, run_b})
        # Only one run could ever succeed; the losing run must have 0 successes.
        winner_ok = outcomes["A"][0] if final["run_id"] == run_a else outcomes["B"][0]
        loser_ok = outcomes["B"][0] if final["run_id"] == run_a else outcomes["A"][0]
        self.assertGreater(winner_ok, 0)
        self.assertEqual(loser_ok, 0)
        self.assertFalse(path.with_suffix(".pending").exists())


if __name__ == "__main__":
    unittest.main()
