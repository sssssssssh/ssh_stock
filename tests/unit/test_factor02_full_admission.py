"""Offline startup boundaries; never creates a container, database or live lease."""

import ast
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import business_recalc_measure as driver
from scripts import factor02_measurement as measurement
from scripts import factor02_runtime_contract as runtime
from scripts import factor02_wave_launcher as launcher


class CanonicalDriverCheckoutTests(unittest.TestCase):
    def test_actual_driver_status_accepts_only_canonical_line_endings(self):
        tree = ast.parse(Path(driver.__file__).read_text(encoding="utf-8"))
        commands = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
                    and isinstance(n.func, ast.Attribute) and n.func.attr == "check_output"
                    and n.args and isinstance(n.args[0], ast.List)
                    and all(isinstance(v, ast.Constant) for v in n.args[0].elts)
                    and "status" in ast.literal_eval(n.args[0])]
        self.assertEqual(len(commands), 1)
        command = ast.literal_eval(commands[0].args[0])
        # A local repository models Linux's lack of the Windows system config.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            env = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root, env=env,
                                               stderr=subprocess.DEVNULL, timeout=5)
            git("init", "-q")
            git("config", "core.autocrlf", "true")
            git("config", "user.name", "offline-fixture")
            git("config", "user.email", "offline@example.invalid")
            source = root/"fixture.py"
            source.write_bytes(b"value = 1\r\n")
            git("add", "fixture.py")
            git("commit", "-qm", "offline fixture")
            git("config", "core.autocrlf", "false")
            self.assertTrue(git("status", "--porcelain"))
            self.assertFalse(subprocess.check_output(command, cwd=root, env=env, timeout=5))
            source.write_bytes(b"value = 2\r\n")
            self.assertTrue(subprocess.check_output(command, cwd=root, env=env, timeout=5))
            source.write_bytes(b"value = 1\r\n")
            (root/"untracked.py").write_bytes(b"new = True\n")
            self.assertTrue(subprocess.check_output(command, cwd=root, env=env, timeout=5))


class FullStartupDiagnosticTests(unittest.TestCase):
    def setUp(self):
        measurement.reset_startup()

    def test_all_declared_stages_have_finite_safe_identifiers(self):
        expected = {"ENTRYPOINT", "ARGUMENTS", "EXECUTION_IDENTITY", "IDENTITY_MOUNT",
                    "ENVIRONMENT", "CHECKOUT", "IMAGE_POLICY", "CREDENTIAL_VALIDATION",
                    "LEASE_WAIT", "LEASE_VALIDATION", "PG_IDENTITY", "DATABASE_CONNECTION",
                    "DATABASE_SCHEMA", "SYNTHETIC_DATA_PREPARATION", "BUSINESS_CONFIGURATION",
                    "MEASUREMENT_SETUP", "ROOT_START", "BUSINESS_DISPATCH", "TRANSACTION",
                    "PUBLICATION", "CLEANUP"}
        self.assertEqual(measurement.STARTUP_STAGES, expected)

    def test_actual_entrypoint_unknown_callback_retains_boundary_without_text(self):
        def private(*args):
            raise ValueError("synthetic-private-exception")
        with patch.object(sys, "argv", ["business_recalc_measure", "--factor-02",
                "--output", "offline.json", "--run-id", "invalid"]), \
             patch.object(measurement, "configure", side_effect=private):
            try:
                driver.main()
            except ValueError as error:
                result = measurement.executor_failure_details(error)
        self.assertEqual(result["failure_stage"], "ARGUMENTS")
        self.assertEqual(result["source_module"], "scripts/business_recalc_measure.py")
        self.assertEqual(result["source_function"], "main")
        self.assertGreater(result["source_line"], 0)
        self.assertNotIn("synthetic-private-exception", json.dumps(result))
        self.assertEqual(result["error_code"], "F02_STARTUP_OR_EXECUTOR_FAILURE")

    def test_phase_failure_is_sticky_through_cleanup(self):
        with measurement.startup_phase("ARGUMENTS"):
            pass
        try:
            with measurement.startup_phase("DATABASE_SCHEMA"):
                raise ValueError("synthetic")
        except ValueError:
            pass
        with measurement.startup_phase("CLEANUP"):
            pass
        state = measurement.startup_snapshot()
        self.assertEqual(state["failure_stage"], "DATABASE_SCHEMA")
        self.assertEqual(state["last_completed_stage"], "ARGUMENTS")

    def test_unknown_stage_cannot_enter_diagnostic_state(self):
        with self.assertRaises(ValueError):
            with measurement.startup_phase("synthetic-private-stage"):
                self.fail("unknown stage must not execute")
        self.assertNotIn("synthetic-private-stage", json.dumps(measurement.startup_snapshot()))

    def test_reset_cannot_inherit_a_previous_failure(self):
        try:
            with measurement.startup_phase("PG_IDENTITY"):
                raise ValueError("synthetic")
        except ValueError:
            pass
        measurement.reset_startup()
        self.assertEqual(measurement.startup_snapshot()["failure_stage"], "ENTRYPOINT")
        self.assertIsNone(measurement.startup_snapshot()["last_completed_stage"])

    def test_forged_code_and_phase_without_trusted_stack_stay_unknown(self):
        try:
            with measurement.startup_phase("PUBLICATION"):
                raise ValueError("F02_CREDENTIAL_FILE")
        except ValueError as error:
            result = measurement.executor_failure_details(error)
        self.assertEqual(result["failure_stage"], "UNKNOWN")
        self.assertEqual(result["error_code"], "F02_STARTUP_OR_EXECUTOR_FAILURE")
        self.assertIsNone(result["source_module"])

    def test_reloaded_main_code_is_the_same_trusted_code(self):
        namespace = {"__name__": "__main__", "__file__": driver.__file__}
        tree = ast.parse(Path(driver.__file__).read_text(encoding="utf-8"))
        tree.body = [n for n in tree.body if not isinstance(n, ast.If)]
        exec(compile(tree, driver.__file__, "exec"), namespace)
        with patch.object(sys, "argv", ["business_recalc_measure", "--factor-02",
                "--output", "offline.json", "--optimized"]):
            try:
                namespace["main"]()
            except ValueError as error:
                result = measurement.executor_failure_details(error)
        self.assertEqual(result["failure_stage"], "ARGUMENTS")
        self.assertEqual(result["error_code"], "F02_CONFLICTING_MODE")

    def test_no_diagnostic_identity_can_enable_the_closed_formal_policy(self):
        with patch.object(runtime, "EXECUTION_POLICY_SHA256", None):
            with self.assertRaisesRegex(ValueError, "F02_IMAGE_POLICY_HOLD"):
                runtime.require_policy()

    def test_real_module_entry_failure_has_a_safe_receipt_and_nonzero_exit(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)/"offline.json"
            result = subprocess.run([sys.executable, "-B", "-m",
                "scripts.business_recalc_measure", "--factor-02", "--optimized",
                "--output", str(output), "--run-id", "00000000-0000-4000-8000-000000000001"],
                capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 1)
            receipt = json.loads(output.with_suffix(".failure.json").read_text())
            self.assertEqual(receipt["failure_stage"], "ARGUMENTS")
            self.assertEqual(receipt["error_code"], "F02_CONFLICTING_MODE")
            self.assertEqual(receipt["commit"], "UNCONFIRMED")
            self.assertEqual(receipt["status"], "FAILED")
            self.assertFalse(output.exists())
            self.assertNotIn(b"Traceback", result.stderr)

    def test_actual_lease_read_failure_has_a_trusted_location(self):
        from tests.unit.test_factor02_runtime_contract import config

        with patch.object(runtime, "APPROVED_POLICY_SHA256", runtime.policy_identity()):
            identity = runtime.identity_from_config(config())
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"lease.json"
            path.write_text("synthetic-invalid-json")
            try:
                measurement.verify_lease(path, identity.values()["run_id"], expected=identity)
            except ValueError as error:
                result = measurement.executor_failure_details(error)
        self.assertEqual(result["source_function"], "verify_lease")
        self.assertNotIn("synthetic-invalid-json", json.dumps(result))

    def test_registered_pg_boundary_keeps_unknown_driver_exception_private(self):
        from scripts import v14_test_database as database

        engine = unittest.mock.MagicMock()
        engine.connect.return_value.__enter__.side_effect = ValueError("synthetic-private-db")
        with patch.dict(os.environ, TEST_DATABASE_URL="postgresql://localhost/offline_test",
                        V14_TEST_INSTANCE="00000000-0000-4000-8000-000000000001"), \
             patch.object(database, "create_engine", return_value=engine):
            try:
                database.verified_test_url()
            except ValueError as error:
                result = measurement.executor_failure_details(error)
        self.assertEqual(result["failure_stage"], "PG_IDENTITY")
        self.assertEqual(result["source_module"], "scripts/v14_test_database.py")
        self.assertEqual(result["source_function"], "verified_test_url")
        self.assertNotIn("synthetic-private-db", json.dumps(result))
        engine.dispose.assert_called_once()

    def test_failed_phase_never_marks_that_stage_completed(self):
        for stage in measurement.STARTUP_STAGES:
            measurement.reset_startup()
            try:
                with measurement.startup_phase(stage):
                    raise ValueError("synthetic")
            except ValueError:
                pass
            self.assertEqual(measurement.startup_snapshot(),
                             dict(failure_stage=stage, last_completed_stage=None))

    def test_successful_phase_records_only_the_completed_stage(self):
        for stage in measurement.STARTUP_STAGES:
            measurement.reset_startup()
            with measurement.startup_phase(stage):
                pass
            self.assertEqual(measurement.startup_snapshot()["last_completed_stage"], stage)

    def test_keyboard_interrupt_does_not_make_cleanup_the_root_failure(self):
        try:
            with measurement.startup_phase("ROOT_START"):
                raise KeyboardInterrupt()
        except KeyboardInterrupt:
            pass
        with measurement.startup_phase("CLEANUP"):
            pass
        self.assertEqual(measurement.startup_snapshot()["failure_stage"], "ROOT_START")

    def test_untrusted_function_named_main_is_not_a_trusted_entrypoint(self):
        namespace = {}
        exec("def main():\n    raise ValueError('F02_CREDENTIAL_FILE')", namespace)
        try:
            namespace["main"]()
        except ValueError as error:
            result = measurement.executor_failure_details(error)
        self.assertEqual(result["failure_stage"], "UNKNOWN")
        self.assertIsNone(result["source_module"])

    def test_forged_exception_diagnostic_attributes_are_ignored(self):
        error = ValueError("synthetic")
        error.failure_stage = "PUBLICATION"
        error.source_module = "synthetic-private-path"
        error.last_completed_stage = "PUBLICATION"
        result = measurement.executor_failure_details(error)
        self.assertEqual(result["failure_stage"], "UNKNOWN")
        self.assertIsNone(result["last_completed_stage"])
        self.assertNotIn("synthetic-private-path", json.dumps(result))

    def test_startup_progress_does_not_mutate_business_identity_or_lease(self):
        before = runtime.APPROVED_POLICY_SHA256
        with measurement.startup_phase("LEASE_VALIDATION"):
            pass
        self.assertIs(runtime.APPROVED_POLICY_SHA256, before)
        self.assertFalse(hasattr(measurement.startup_snapshot(), "execution_authorized"))

    def test_another_context_cannot_inherit_startup_state(self):
        from contextvars import Context

        with measurement.startup_phase("ARGUMENTS"):
            pass
        fresh = Context().run(measurement.startup_snapshot)
        self.assertIsNone(fresh["last_completed_stage"])

    def test_snapshot_is_a_copy_not_a_mutable_authority(self):
        value = measurement.startup_snapshot()
        value["failure_stage"] = "synthetic-private-stage"
        self.assertEqual(measurement.startup_snapshot()["failure_stage"], "ENTRYPOINT")

    def test_actual_argument_failure_does_not_echo_the_input(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)/"offline.json"
            result = subprocess.run([sys.executable, "-B", "-m",
                "scripts.business_recalc_measure", "--factor-02", "--months",
                "synthetic-private-argument", "--output", str(output), "--run-id",
                "00000000-0000-4000-8000-000000000001"], capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 1)
            receipt = json.loads(output.with_suffix(".failure.json").read_text())
            self.assertEqual(receipt["failure_stage"], "ARGUMENTS")
            self.assertNotIn(b"synthetic-private-argument", result.stdout+result.stderr)
            self.assertNotIn("synthetic-private-argument", json.dumps(receipt))

    def test_patched_function_cannot_add_an_untrusted_source_name(self):
        def private_function_name(*args):
            raise ValueError("F02_CREDENTIAL_FILE")
        with patch.object(measurement, "configure", private_function_name):
            try:
                measurement.configure()
            except ValueError as error:
                result = measurement.executor_failure_details(error)
        self.assertIsNone(result["source_module"])
        self.assertNotIn("private_function_name", json.dumps(result))

    def test_diagnostic_helper_failure_still_exits_without_traceback(self):
        program = """
import runpy
from scripts import factor02_measurement as measurement
def unavailable(*args):
    raise RuntimeError('synthetic-private-diagnostic-failure')
measurement.executor_failure_details = unavailable
runpy.run_module('scripts.business_recalc_measure', run_name='__main__')
"""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)/"offline.json"
            result = subprocess.run([sys.executable, "-B", "-c", program, "--factor-02",
                "--optimized", "--output", str(output), "--run-id",
                "00000000-0000-4000-8000-000000000001"], capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 1)
            self.assertNotIn(b"synthetic-private-diagnostic-failure", result.stdout+result.stderr)
            self.assertNotIn(b"Traceback", result.stdout+result.stderr)
            self.assertFalse(output.exists())
            self.assertFalse(output.with_suffix(".root-start.json").exists())

    def test_actual_v14_rejection_preserves_only_a_fixed_safe_code(self):
        from scripts import v14_test_database as database

        with patch.dict(os.environ, TEST_DATABASE_URL="", V14_TEST_INSTANCE=""):
            try:
                database.verified_test_url()
            except RuntimeError as error:
                result = measurement.executor_failure_details(error)
        self.assertEqual(result["error_code"], "V14_EXPLICIT_MARKED_PG17_REQUIRED")
        self.assertEqual(result["failure_stage"], "PG_IDENTITY")


class CurrentAdmissionProtectionTests(unittest.TestCase):
    def test_all_three_consumed_waves_fail_before_scope_or_host_operations(self):
        self.assertIsNone(runtime.APPROVED_POLICY_SHA256)
        self.assertIsNone(launcher.APPROVED_WAVE_ID)
        self.assertIsNone(launcher.APPROVED_SCOPE_PATH)
        with patch.object(runtime, "APPROVED_POLICY_SHA256", runtime.policy_identity()), \
             patch.object(launcher, "approved_scope") as scope:
            for wave in ("f129cd9d-a474-42b8-9f35-1e25a6052583",
                         "d12a4e4f-974b-4ba8-8eb1-abb64bc1f743",
                         "16e42bfe-b412-4e0b-b6fc-501fefcb8606"):
                with self.subTest(wave=wave), self.assertRaisesRegex(
                        ValueError, "F02_WAVE_NOT_AUTHORIZED"):
                    launcher.authorize(dict(wave_id=wave))
            scope.assert_not_called()

    def test_diagnostic_schema_never_becomes_a_formal_authorization(self):
        with patch.object(launcher, "approved_scope") as scope:
            with self.assertRaises(ValueError):
                launcher.authorize(dict(schema="factor02.diagnostic-identity.v1"))
            scope.assert_not_called()

    def test_v13_current_sources_and_historical_v12_are_separate(self):
        from scripts import factor02_cpd_admission as admission

        current = json.loads(Path("docs/acceptance/factor02_measurement_sources_v13.json")
                             .read_text(encoding="utf-8"))
        self.assertEqual(current["schema"], "factor02.measurement-sources.v13")
        self.assertEqual(current["sources"], admission.HISTORICAL_V13_PINNED_SOURCES)
        self.assertIs(current["execution_authorized"], False)
        baseline = "24b8bdc76b9c1bc02b02ecfaa89b0c917a4bb6e0"
        self.assertEqual(current["prepared_against_commit"], baseline)
        self.assertEqual(current["historical_contracts"]["v12"], baseline)
        for name, digest in current["sources"].items():
            self.assertEqual(hashlib.sha256(subprocess.check_output(["git", "show",
                "fc164e1f08028498d76fade256b2f128888b3af5:"+name], timeout=5))
                             .hexdigest(), digest)
        historical = subprocess.check_output(["git", "show", baseline+
            ":docs/acceptance/factor02_measurement_sources_v12.json"], timeout=5)
        self.assertEqual(Path("docs/acceptance/factor02_measurement_sources_v12.json")
                         .read_bytes().replace(b"\r\n", b"\n"), historical)

    def test_v3_covers_all_modules_and_all_current_functions_without_authority(self):
        from tests.unit.test_factor02_wave_launcher import (
            PROTECTED_SAFETY_MODULES,
            qualified_safety_functions,
        )

        contract = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v3.json")
                              .read_text(encoding="utf-8"))
        self.assertEqual(contract["baseline_commit"],
                         "24b8bdc76b9c1bc02b02ecfaa89b0c917a4bb6e0")
        self.assertEqual(set(contract["protected_modules"]), set(PROTECTED_SAFETY_MODULES))
        self.assertIs(contract["execution_authorized"], False)
        self.assertEqual(contract["historical_function_nodes"], 187)
        self.assertEqual(contract["unchanged_historical_function_nodes"], 181)
        count = sum(len(qualified_safety_functions(ast.parse(subprocess.check_output(
            ["git", "show", "fc164e1f08028498d76fade256b2f128888b3af5:"+name], timeout=5))))
            for name in PROTECTED_SAFETY_MODULES)
        self.assertEqual(count, contract["current_function_nodes"])
        raw = subprocess.check_output(["git", "show", contract["baseline_commit"]+":"+
            contract["previous_contract"]], timeout=5)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), contract["previous_contract_git_sha256"])


if __name__ == "__main__":
    unittest.main()
