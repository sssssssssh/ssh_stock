"""Bounded checkout and startup evidence; no Docker, database or operational lease."""

import json
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from scripts import factor02_cpd_admission as admission
from scripts import factor02_measurement as measurement
from scripts import factor02_runtime_contract as runtime
from scripts import factor02_wave_launcher as launcher

RUN = "00000000-0000-4000-8000-000000000001"


class CheckoutStartupTests(unittest.TestCase):
    def expected(self, **changes):
        return runtime.TrustedIdentity(tuple(dict(harness_sha="1"*40, **changes).items()))

    def test_slower_checkout_keeps_all_checks_and_one_shared_budget(self):
        commands = []
        outputs = iter((b"1"*40, b"", b""))
        ticks = iter((0, 0, 1, 1, 9, 9, 12))
        def run(command, **kwargs):
            commands.append((command, kwargs["timeout"]))
            return SimpleNamespace(returncode=0, stdout=next(outputs))
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(time, "monotonic", side_effect=lambda: next(ticks)), \
             patch.object(runtime.subprocess, "run", side_effect=run):
            runtime.verify_checkout(self.expected(), Path(directory))
        self.assertEqual(len(commands), 3)
        self.assertEqual([v[1] for v in commands], [30, 29, 21])
        self.assertEqual(commands[0][0][-2:], ["rev-parse", "HEAD"])
        self.assertEqual(commands[1][0][-3:], ["status", "--porcelain", "--untracked-files=all"])
        self.assertEqual(commands[2][0][-6:],
                         ["diff", runtime.BUSINESS_SHA, "--", "backend", "config", "migrations"])
        for command, _ in commands:
            self.assertIn("core.autocrlf=true", command)

    def test_timeout_remains_finite_and_is_not_retried(self):
        with patch.object(runtime.subprocess, "run", side_effect=subprocess.TimeoutExpired(
                "synthetic-private-command", 30)) as run:
            with self.assertRaisesRegex(ValueError, "^F02_CHECKOUT_TIMEOUT$"):
                runtime.verify_checkout(self.expected(), Path.cwd())
        self.assertEqual(run.call_count, 1)

    def test_elapsed_shared_budget_refuses_before_subprocess(self):
        with patch.object(time, "monotonic", side_effect=(0, 31)), \
             patch.object(runtime.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "^F02_CHECKOUT_TIMEOUT$"):
                runtime.verify_checkout(self.expected(), Path.cwd())
        run.assert_not_called()

    def test_original_deadline_retains_exit_reserve(self):
        with patch.object(time, "time", return_value=1000), \
             patch.object(runtime.subprocess, "run", side_effect=subprocess.TimeoutExpired(
                 "synthetic", 3)) as run:
            with self.assertRaisesRegex(ValueError, "^F02_CHECKOUT_TIMEOUT$"):
                runtime.verify_checkout(self.expected(hard_deadline_epoch=1333), Path.cwd())
        self.assertGreater(run.call_args.kwargs["timeout"], 0)
        self.assertLessEqual(run.call_args.kwargs["timeout"], 3)

    def test_insufficient_exit_budget_is_rejected(self):
        with patch.object(time, "time", return_value=1000), \
             patch.object(runtime.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "^F02_CHECKOUT_BUDGET$"):
                runtime.verify_checkout(self.expected(hard_deadline_epoch=1330), Path.cwd())
        run.assert_not_called()

    def test_nonzero_git_exit_is_not_an_empty_success(self):
        with patch.object(runtime.subprocess, "run", return_value=SimpleNamespace(
                returncode=1, stdout=b"")) as run:
            with self.assertRaisesRegex(ValueError, "^F02_CHECKOUT_IDENTITY$"):
                runtime.verify_checkout(self.expected(), Path.cwd())
        self.assertEqual(run.call_count, 1)

    def test_post_command_deadline_cannot_return_success(self):
        with patch.object(time, "monotonic", side_effect=(0, 0, 31)), \
             patch.object(runtime.subprocess, "run", return_value=SimpleNamespace(
                 returncode=0, stdout=b"1"*40)):
            with self.assertRaisesRegex(ValueError, "^F02_CHECKOUT_TIMEOUT$"):
                runtime.verify_checkout(self.expected(), Path.cwd())

    def test_repository_facts_uses_the_same_fixed_canonical_and_bounded_git(self):
        calls = []
        def run(command, **kwargs):
            calls.append((command, kwargs["timeout"]))
            output = b"1"*40 if "rev-parse" in command else b""
            return SimpleNamespace(returncode=0, stdout=output)
        with patch.object(admission.subprocess, "run", side_effect=run):
            facts = admission.repository_facts(Path.cwd())
        self.assertTrue(facts["pinned_sources_verified"])
        self.assertEqual(facts["dirty_paths"], [])
        self.assertEqual(len(calls), 4)
        for command, timeout in calls:
            self.assertIn("core.autocrlf=true", command)
            self.assertGreater(timeout, 0)
            self.assertLessEqual(timeout, 30)

    def test_repository_facts_timeout_is_finite_no_retry_or_raw_text(self):
        with patch.object(admission.subprocess, "run", side_effect=subprocess.TimeoutExpired(
                "synthetic-private-command", 30)) as run:
            with self.assertRaisesRegex(ValueError, "^CPD_GIT_TIMEOUT$"):
                admission.repository_facts(Path.cwd())
        self.assertEqual(run.call_count, 1)

    def test_consumed_wave_is_closed_before_any_resource_or_approval_read(self):
        self.assertIsNone(runtime.APPROVED_POLICY_SHA256)
        self.assertNotEqual(launcher.APPROVED_WAVE_ID, "d12a4e4f-974b-4ba8-8eb1-abb64bc1f743")
        host = Mock(spec=launcher.Host)
        with patch.object(runtime, "APPROVED_POLICY_SHA256", runtime.policy_identity()), \
             patch.object(launcher, "approved_scope") as approved:
            with self.assertRaisesRegex(ValueError, "^F02_WAVE_NOT_AUTHORIZED$"):
                launcher.Launcher(dict(wave_id="d12a4e4f-974b-4ba8-8eb1-abb64bc1f743"), host).run()
        approved.assert_not_called()
        for method in (host.identity, host.prepare, host.volume, host.create, host.start):
            method.assert_not_called()


class SafeStartupFailureTests(unittest.TestCase):
    def configuration_error(self):
        args = SimpleNamespace(optimized=True, biz03_once=False, profile=False,
                               candidate_diagnostics=False, phase_file=None)
        try:
            measurement.configure(args, {})
        except ValueError as error:
            return error
        self.fail("configuration must be rejected")

    def test_registered_error_code_and_location_are_preserved(self):
        detail = measurement.executor_failure_details(self.configuration_error())
        self.assertEqual(detail["error_code"], "F02_CONFLICTING_MODE")
        self.assertEqual(detail["failure_stage"], "ARGUMENTS")
        self.assertEqual(detail["source_module"], "scripts/factor02_measurement.py")
        self.assertEqual(detail["source_function"], "configure")
        self.assertGreater(detail["source_line"], 0)

    def test_checkout_timeout_preserves_specific_safe_location(self):
        with patch.object(runtime.subprocess, "run", side_effect=subprocess.TimeoutExpired(
                "synthetic-private-command", 30)):
            try:
                runtime.verify_checkout(
                    runtime.TrustedIdentity((("harness_sha", "1"*40),)), Path.cwd())
            except ValueError as error:
                detail = measurement.executor_failure_details(error)
        self.assertEqual(detail["error_code"], "F02_CHECKOUT_TIMEOUT")
        self.assertEqual(detail["failure_stage"], "CHECKOUT")
        self.assertEqual(detail["source_function"], "git")
        self.assertEqual(detail["source_module"], "scripts/factor02_runtime_contract.py")
        self.assertNotIn("synthetic-private-command", json.dumps(detail))

    def test_unknown_exception_is_generic(self):
        detail = measurement.executor_failure_details(RuntimeError("synthetic-private-text"))
        self.assertEqual(detail["error_code"], "F02_STARTUP_OR_EXECUTOR_FAILURE")
        self.assertEqual(detail["failure_stage"], "UNKNOWN")
        self.assertNotIn("synthetic-private-text", json.dumps(detail))

    def test_forged_known_code_without_trusted_provenance_is_rejected(self):
        try:
            raise ValueError("F02_CREDENTIAL_FILE")
        except ValueError as error:
            detail = measurement.executor_failure_details(error)
        self.assertEqual(detail["error_code"], "F02_STARTUP_OR_EXECUTOR_FAILURE")
        self.assertIsNone(detail["source_module"])

    def test_untrusted_callback_cannot_inherit_a_trusted_caller_code(self):
        class UntrustedInput:
            @property
            def optimized(self):
                raise ValueError("F02_CREDENTIAL_FILE")
        try:
            measurement.configure(UntrustedInput(), {})
        except ValueError as error:
            detail = measurement.executor_failure_details(error)
        self.assertEqual(detail["error_code"], "F02_STARTUP_OR_EXECUTOR_FAILURE")

    def assert_private(self, secret):
        error = self.configuration_error()
        error.args = (secret,)
        detail = measurement.executor_failure_details(error)
        self.assertEqual(detail["error_code"], "F02_STARTUP_OR_EXECUTOR_FAILURE")
        self.assertNotIn(secret, json.dumps(detail))

    def test_forged_f02_prefix_does_not_leak(self):
        self.assert_private("F02_SYNTHETIC_PRIVATE_TOKEN")

    def test_password_text_does_not_leak(self):
        self.assert_private("password=synthetic-secret-marker")

    def test_connection_string_does_not_leak(self):
        self.assert_private("postgresql://synthetic:private-marker@invalid/test")

    def test_token_text_does_not_leak(self):
        self.assert_private("Token synthetic-private-marker")

    def test_machine_path_does_not_leak(self):
        self.assert_private(str(Path.cwd()/"synthetic-private-marker"))

    def test_exception_chaining_does_not_expose_inner_text(self):
        try:
            try:
                raise ValueError("synthetic-inner-secret")
            except ValueError as error:
                raise RuntimeError("synthetic-outer-secret") from error
        except RuntimeError as error:
            detail = measurement.executor_failure_details(error)
        self.assertNotIn("synthetic-inner-secret", json.dumps(detail))
        self.assertNotIn("synthetic-outer-secret", json.dumps(detail))
        self.assertEqual(detail["error_code"], "F02_STARTUP_OR_EXECUTOR_FAILURE")

    def test_custom_exception_class_name_is_not_exported(self):
        error = type("SYNTHETIC_PRIVATE_CLASS", (Exception,), {})("synthetic")
        detail = measurement.executor_failure_details(error)
        self.assertEqual(detail["error_class"], "Exception")
        self.assertNotIn("SYNTHETIC_PRIVATE_CLASS", json.dumps(detail))

    def test_receipt_is_additive_v1_failure_and_never_confirmed_commit(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)/"result.json"
            self.assertTrue(measurement.record_executor_failure(
                ["--output", str(output), "--run-id", RUN], self.configuration_error()))
            value = json.loads(output.with_suffix(".failure.json").read_text())
        self.assertEqual(value["schema"], "factor02.executor-failure.v1")
        self.assertEqual(value["error_code"], "F02_CONFLICTING_MODE")
        self.assertEqual(value["status"], "FAILED")
        self.assertEqual(value["commit"], "UNCONFIRMED")
        self.assertEqual(value["cleanup"], "RETAINED")

    def test_write_failure_does_not_retry_or_claim_success(self):
        with patch.object(measurement, "write_new",
                          side_effect=PermissionError("private")) as write:
            self.assertFalse(measurement.record_executor_failure(
                ["--output", "offline.json", "--run-id", RUN], self.configuration_error()))
        self.assertEqual(write.call_count, 1)

    def test_existing_failure_evidence_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)/"result.json"
            failure = output.with_suffix(".failure.json")
            failure.write_bytes(b"OFFLINE_SENTINEL")
            self.assertFalse(measurement.record_executor_failure(
                ["--output", str(output), "--run-id", RUN], self.configuration_error()))
            self.assertEqual(failure.read_bytes(), b"OFFLINE_SENTINEL")


class CheckoutSnapshotPerformanceAndSafetyTests(unittest.TestCase):
    def _mock_git(self, file_list, *, head=b"a" * 40):
        def run(command, **kwargs):
            if "diff" in command and "--name-only" in command:
                return SimpleNamespace(returncode=0, stdout=b"")
            if "ls-files" in command and "--cached" in command:
                return SimpleNamespace(returncode=0, stdout=b"\0".join(file_list) + b"\0")
            if "ls-files" in command and "--unmerged" in command:
                return SimpleNamespace(returncode=0, stdout=b"")
            if "ls-files" in command and "--others" in command:
                return SimpleNamespace(returncode=0, stdout=b"")
            if "diff" in command:
                return SimpleNamespace(returncode=0, stdout=b"")
            if "rev-parse" in command:
                return SimpleNamespace(returncode=0, stdout=head)
            raise AssertionError(f"unexpected git command: {command}")

        return run

    def test_checkout_snapshot_deduplicates_ancestor_lstat_and_matches_hashes(self):
        import hashlib

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            nested = root / "pkg" / "sub"
            nested.mkdir(parents=True)
            names = [f"pkg/sub/f{i}.py" for i in range(6)]
            expected_sources = {}
            for idx, rel in enumerate(names):
                payload = f"line1-{idx}\r\nline2-{idx}\n".encode()
                (root / rel).write_bytes(payload)
                expected_sources[rel] = hashlib.sha256(
                    payload.replace(b"\r\n", b"\n")
                ).hexdigest()

            lstat_counts = {}
            real_lstat = Path.lstat

            def counted_lstat(path_obj):
                key = str(path_obj)
                lstat_counts[key] = lstat_counts.get(key, 0) + 1
                return real_lstat(path_obj)

            with patch.object(
                runtime.subprocess,
                "run",
                side_effect=self._mock_git([n.encode() for n in names]),
            ), patch.object(Path, "lstat", autospec=True, side_effect=counted_lstat):
                snap = runtime.checkout_snapshot(root)

            self.assertEqual(snap["sources"], expected_sources)
            self.assertEqual(lstat_counts[str(nested)], 1)
            self.assertEqual(lstat_counts[str(root / "pkg")], 1)
            for rel in names:
                self.assertEqual(lstat_counts[str(root / rel)], 1)

    def test_checkout_snapshot_rejects_symlink_or_reparse_on_dir_and_file(self):
        import stat as stat_mod

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            nested = root / "pkg"
            nested.mkdir()
            target = nested / "mod.py"
            target.write_bytes(b"x = 1\n")
            real_lstat = Path.lstat

            def fake_file_symlink(path_obj):
                info = real_lstat(path_obj)
                if path_obj == target:
                    return SimpleNamespace(st_mode=stat_mod.S_IFLNK | 0o777)
                return info

            def fake_dir_reparse(path_obj):
                info = real_lstat(path_obj)
                if path_obj == nested:
                    return SimpleNamespace(st_mode=info.st_mode, st_file_attributes=0x400)
                return info

            mock_git = self._mock_git([b"pkg/mod.py"])
            with patch.object(runtime.subprocess, "run", side_effect=mock_git), \
                 patch.object(Path, "lstat", autospec=True, side_effect=fake_file_symlink):
                with self.assertRaisesRegex(ValueError, "^F02_IDENTITY_LINK$"):
                    runtime.checkout_snapshot(root)

            with patch.object(runtime.subprocess, "run", side_effect=mock_git), \
                 patch.object(Path, "lstat", autospec=True, side_effect=fake_dir_reparse):
                with self.assertRaisesRegex(ValueError, "^F02_IDENTITY_LINK$"):
                    runtime.checkout_snapshot(root)

    def test_checkout_snapshot_git_timeout_maps_to_safe_error_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            with patch.object(
                runtime.subprocess,
                "run",
                side_effect=subprocess.TimeoutExpired("private-git", 30),
            ) as run:
                with self.assertRaisesRegex(ValueError, "^F02_CHECKOUT_TIMEOUT$"):
                    runtime.checkout_snapshot(root)
            self.assertEqual(run.call_count, 1)

    def test_checkout_snapshot_hash_deadline_exceeded_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "a.py").write_bytes(b"a\n")
            (root / "b.py").write_bytes(b"b\n")
            with patch.object(
                runtime.subprocess,
                "run",
                side_effect=self._mock_git([b"a.py", b"b.py"]),
            ):
                with self.assertRaisesRegex(ValueError, "^F02_CHECKOUT_TIMEOUT$"):
                    runtime.checkout_snapshot(root, deadline=time.monotonic() - 1.0)
