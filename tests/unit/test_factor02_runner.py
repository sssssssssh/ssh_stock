"""Current execution intent is not an approval file; technical guards stay real."""

import ast
import copy
import hashlib
import json
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from scripts import factor02_measurement as measurement
from scripts import factor02_runner as runner
from scripts import factor02_runtime_contract as runtime
from scripts import factor02_supervisor as supervisor
from scripts import factor02_wave_launcher as launcher
from tests.unit.test_factor02_wave_launcher import OfflineHost, sample


def plan(root, mode="smoke"):
    wave = str(uuid4())
    source = root / "repo"
    temporary = root / "repo.codex_tmp"
    checkout = dict(
        head="1" * 40,
        dirty=mode == "smoke",
        untracked=["new.py"],
        sources={"new.py": "a" * 64},
        staged_diff_sha256="b" * 64,
        unstaged_diff_sha256="c" * 64,
    )
    checkout["fingerprint"] = runtime.digest(checkout)
    return dict(
        schema="factor02.execution-plan.v1",
        execution_mode=mode,
        wave_id=wave,
        business_sha=runtime.BUSINESS_SHA,
        harness_sha="1" * 40,
        checkout=checkout,
        policy_sha256=runtime.policy_identity(),
        budget_seconds=7200 if mode == "smoke" else 28800,
        resources=dict(
            pg=1,
            volumes=1,
            serial_apps=1 if mode == "smoke" else 9,
            concurrent_containers=2,
            new_networks=0,
            new_images=0,
        ),
        expires_epoch=time.time() + (7199 if mode == "smoke" else 28799),
        source=str(source),
        evidence=str(temporary / wave),
        private=str(temporary / "factor02_private" / wave),
        fallback=str(root / "backup" / wave),
        vhdx=str(root / "disk.vhdx"),
        physical_disks=["4" * 64, "4" * 64, "5" * 64],
        vhdx_identity=dict(volume="vhdx", device=1, inode=2),
    )


class ExecutionPlanTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.record = plan(self.root)

    def test_owner_file_and_flags_are_not_read(self):
        with patch.object(launcher, "approved_scope", side_effect=AssertionError("NOT_READ")):
            launcher.authorize(self.record)
        self.assertNotIn("owner_approved", self.record)

    def test_baseline_accepts_clean_fixed_source(self):
        launcher.validate_plan(plan(self.root, "baseline"))

    def test_dirty_baseline_is_rejected(self):
        record = plan(self.root, "baseline")
        record["checkout"]["dirty"] = True
        record["checkout"]["fingerprint"] = runtime.digest(
            {k: v for k, v in record["checkout"].items() if k != "fingerprint"}
        )
        with self.assertRaises(ValueError):
            launcher.validate_plan(record)

    def test_consumed_waves_are_always_rejected(self):
        for wave in launcher.CONSUMED_WAVES:
            with self.subTest(wave=wave), self.assertRaises(ValueError):
                launcher.validate_plan(dict(self.record, wave_id=wave))

    def test_policy_source_scope_and_budget_changes_rejected(self):
        for key, value in (
            ("business_sha", "0" * 40),
            ("harness_sha", "bad"),
            ("policy_sha256", "0" * 64),
            ("budget_seconds", 7201),
            ("execution_mode", "production"),
            ("expires_epoch", time.time() - 1),
            ("resources", {}),
            ("source", str(self.root / "other")),
            ("checkout", {}),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                launcher.validate_plan(dict(self.record, **{key: value}))

    def test_alias_and_path_escape_rejected(self):
        for value in (self.record["source"], str(self.root / ".." / "escape"), "relative"):
            with self.subTest(path=value), self.assertRaises(ValueError):
                launcher.validate_plan(dict(self.record, fallback=value))

    def test_current_policy_pin_still_refuses_mutation(self):
        with patch.dict(runtime.CANDIDATE_POLICY, app_user="root"), self.assertRaises(ValueError):
            launcher.validate_plan(self.record)

    def test_one_smoke_uses_existing_real_monitor_and_guard(self):
        for key in ("evidence", "fallback", "private"):
            Path(self.record[key]).parent.mkdir(parents=True, exist_ok=True)
        host = OfflineHost(self.record)
        result = launcher.Launcher(self.record, host).run()
        self.assertEqual(result["status"], "COMPLETE")
        self.assertEqual(host.events.count("create-PG"), 1)
        self.assertEqual(host.events.count("create-APP"), 1)
        self.assertEqual(len(result["arms"]), 1)
        self.assertIn("admitted", host.events)
        self.assertIn("cleanup", host.events)

    def test_failed_first_arm_never_replaces_app(self):
        for key in ("evidence", "fallback", "private"):
            Path(self.record[key]).parent.mkdir(parents=True, exist_ok=True)
        host = OfflineHost(self.record, fail="create-APP")
        result = launcher.Launcher(self.record, host).run()
        self.assertNotEqual(result["status"], "COMPLETE")
        self.assertLessEqual(host.events.count("create-APP"), 1)

    def test_runtime_lock_rejects_concurrent_and_preserves_existing(self):
        source = self.root / "repo"
        with runner.execution_lock(source):
            path = self.root / "repo.codex_tmp" / "factor02-active.lock"
            original = path.read_bytes()
            with self.assertRaises(FileExistsError):
                with runner.execution_lock(source):
                    self.fail("concurrent execution")
            self.assertEqual(path.read_bytes(), original)
        self.assertFalse(path.exists())

    def test_exception_retains_lock(self):
        with self.assertRaises(RuntimeError):
            with runner.execution_lock(self.root / "repo"):
                raise RuntimeError("unknown exit")
        self.assertTrue((self.root / "repo.codex_tmp" / "factor02-active.lock").exists())

    def test_technical_resource_failure_never_reports_owner_hold(self):
        with patch.object(runner, "execute", side_effect=ValueError("secret-opaque")), patch(
            "builtins.print"
        ) as output:
            self.assertEqual(runner.main(["smoke", "--vhdx", "disk", "--fallback", "backup"]), 2)
        text = output.call_args.args[0]
        self.assertNotIn("secret", text)
        self.assertNotIn("AUTHORIZATION", text)


class SafeErrorTests(unittest.TestCase):
    def test_supervisor_does_not_export_arbitrary_f02_exception_text(self):
        for message in ("F02_FAKE_SUCCESS", "F02_DATABASE_COMMITTED", "F02_secret-private"):
            guard = type("Guard", (), dict(wave_started=0, arm_started=0, arm_limit=1800))()

            def failure(message=message):
                raise ValueError(message)

            result = supervisor.observe_loop(
                guard,
                failure,
                lambda value: None,
                lambda reason: None,
                lambda reason: True,
                clock=lambda: 1,
                sleep=lambda seconds: None,
            )
            self.assertNotIn(message, json.dumps(result))

    def test_spoofed_codes_and_sensitive_errors_are_not_accepted(self):
        for message in (
            "F02_FAKE_SUCCESS",
            "F02_DATABASE_COMMITTED",
            "ordinary",
            "synthetic-password-and-token-redaction-probe",
            "F02_HARD_DEADLINE",
        ):
            try:
                raise ValueError(message)
            except ValueError as exc:
                detail = measurement.executor_failure_details(exc)
            self.assertNotEqual(detail["error_code"], message)
            self.assertNotIn(message, json.dumps(detail))

    def test_smoke_tightens_wave_and_evidence_limits(self):
        initial = sample()
        wave = copy.deepcopy(initial)
        wave["execution_mode"] = "smoke"
        guard = measurement.ResourceGuard(
            "Smoke",
            initial,
            wave_started=initial["sampled"],
            arm_started=initial["sampled"],
            wave_growth_start=wave,
        )
        self.assertEqual(
            (guard.wave_limit, guard.wave_growth_limit, guard.evidence_limit),
            (7200, 4 * measurement.GIB, 128 * 1024**2),
        )
        for key, value in (
            ("evidence_bytes", 128 * 1024**2),
            ("host_ram_free", 0),
            ("db_bytes", 512 * 1024**2),
            ("logical", initial["logical"] + measurement.GIB),
        ):
            changed = dict(initial, **{key: value})
            with self.subTest(field=key), self.assertRaises(ValueError):
                guard.check(changed, now=initial["sampled"], preflight=True)


class CurrentSourceContractTests(unittest.TestCase):
    def test_exact_module_list_and_every_function_are_bound_and_mutations_rejected(self):
        from tests.unit.test_factor02_wave_launcher import (
            PROTECTED_SAFETY_MODULES,
            qualified_safety_functions,
        )

        contract = json.loads(
            Path("docs/acceptance/factor02_safety_ast_contract_v16.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(
            set(contract["modules"]), set(PROTECTED_SAFETY_MODULES) | {"scripts/factor02_runner.py"}
        )
        self.assertIs(contract["execution_authorized"], False)
        checked = 0
        for name, fixed in contract["modules"].items():
            tree = ast.parse(Path(name).read_text(encoding="utf-8"))

            def fingerprint(value):
                return hashlib.sha256(
                    ast.dump(value, include_attributes=False).encode()
                ).hexdigest()

            self.assertEqual(fingerprint(tree), fixed["current_ast_sha256"], name)
            nodes = qualified_safety_functions(tree)
            self.assertEqual(
                {key: fingerprint(node) for key, node in nodes.items()}, fixed["functions"]
            )
            for key in nodes:
                changed = copy.deepcopy(tree)
                qualified_safety_functions(changed)[key].body.insert(0, ast.Raise())
                self.assertNotEqual(fingerprint(changed), fixed["current_ast_sha256"], (name, key))
                checked += 1
        self.assertGreaterEqual(checked, 208)

    def test_v14_current_and_original_v13_git_bytes(self):
        from scripts import factor02_cpd_admission as admission

        latest = json.loads(
            Path("docs/acceptance/factor02_measurement_sources_v26.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(latest["schema"], admission.SOURCE_CONTRACT_VERSION)
        self.assertEqual(latest["sources"], admission.PINNED_SOURCES)
        for name, digest in latest["sources"].items():
            self.assertEqual(
                hashlib.sha256(Path(name).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                digest,
                name,
            )
        for path in ("docs/acceptance/factor02_measurement_sources_v23.json",
                     "docs/acceptance/factor02_safety_ast_contract_v13.json"):
            self.assertEqual(Path(path).read_bytes().replace(b"\r\n", b"\n"),
                subprocess.check_output(["git", "show",
                    latest["prepared_against_commit"]+":"+path], timeout=5))
        v23 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v23.json")
                         .read_text(encoding="utf-8"))
        for path in ("docs/acceptance/factor02_measurement_sources_v22.json",
                     "docs/acceptance/factor02_safety_ast_contract_v12.json"):
            self.assertEqual(Path(path).read_bytes().replace(b"\r\n", b"\n"),
                subprocess.check_output(["git", "show",
                    v23["prepared_against_commit"]+":"+path], timeout=5))
        v22 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v22.json")
                         .read_text(encoding="utf-8"))
        for path in ("docs/acceptance/factor02_measurement_sources_v21.json",
                     "docs/acceptance/factor02_safety_ast_contract_v11.json"):
            self.assertEqual(Path(path).read_bytes().replace(b"\r\n", b"\n"),
                subprocess.check_output(["git", "show",
                    v22["prepared_against_commit"]+":"+path], timeout=5))
        v21 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v21.json")
                         .read_text(encoding="utf-8"))
        for path in ("docs/acceptance/factor02_measurement_sources_v20.json",
                     "docs/acceptance/factor02_safety_ast_contract_v10.json"):
            self.assertEqual(Path(path).read_bytes().replace(b"\r\n", b"\n"),
                subprocess.check_output(["git", "show",
                    v21["prepared_against_commit"]+":"+path], timeout=5))
        v20 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v20.json")
                         .read_text(encoding="utf-8"))
        for path in ("docs/acceptance/factor02_measurement_sources_v19.json",
                     "docs/acceptance/factor02_safety_ast_contract_v9.json"):
            self.assertEqual(Path(path).read_bytes().replace(b"\r\n", b"\n"),
                subprocess.check_output(["git", "show",
                    v20["prepared_against_commit"]+":"+path], timeout=5))
        v19 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v19.json")
                         .read_text(encoding="utf-8"))
        for path in ("docs/acceptance/factor02_measurement_sources_v18.json",
                     "docs/acceptance/factor02_safety_ast_contract_v8.json"):
            self.assertEqual(Path(path).read_bytes().replace(b"\r\n", b"\n"),
                subprocess.check_output(["git", "show",
                    v19["prepared_against_commit"]+":"+path], timeout=5))
        v18 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v18.json")
                         .read_text(encoding="utf-8"))
        for path in ("docs/acceptance/factor02_measurement_sources_v17.json",
                     "docs/acceptance/factor02_safety_ast_contract_v7.json"):
            self.assertEqual(Path(path).read_bytes().replace(b"\r\n", b"\n"),
                subprocess.check_output(["git", "show",
                    v18["prepared_against_commit"]+":"+path], timeout=5))
        v17 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v17.json")
                         .read_text(encoding="utf-8"))
        for path in ("docs/acceptance/factor02_measurement_sources_v16.json",
                     "docs/acceptance/factor02_safety_ast_contract_v6.json"):
            self.assertEqual(Path(path).read_bytes().replace(b"\r\n", b"\n"),
                subprocess.check_output(["git", "show",
                    v17["prepared_against_commit"]+":"+path], timeout=5))
        v16 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v16.json")
                         .read_text(encoding="utf-8"))
        for path in ("docs/acceptance/factor02_measurement_sources_v15.json",
                     "docs/acceptance/factor02_safety_ast_contract_v5.json"):
            self.assertEqual(Path(path).read_bytes().replace(b"\r\n", b"\n"),
                subprocess.check_output(["git", "show",
                    v16["prepared_against_commit"]+":"+path], timeout=5))
        v15 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v15.json")
                         .read_text(encoding="utf-8"))
        for path in ("docs/acceptance/factor02_measurement_sources_v14.json",
                     "docs/acceptance/factor02_safety_ast_contract_v4.json"):
            self.assertEqual(Path(path).read_bytes().replace(b"\r\n", b"\n"),
                subprocess.check_output(["git", "show",
                    v15["prepared_against_commit"]+":"+path], timeout=5))
        previous = json.loads(Path("docs/acceptance/factor02_measurement_sources_v14.json")
                              .read_text(encoding="utf-8"))
        path = "docs/acceptance/factor02_measurement_sources_v13.json"
        self.assertEqual(
            Path(path).read_bytes().replace(b"\r\n", b"\n"),
            subprocess.check_output(
                ["git", "show", previous["prepared_against_commit"] + ":" + path], timeout=5
            ),
        )


class DevelopmentSnapshotTests(unittest.TestCase):
    def test_real_git_staged_unstaged_untracked_and_crlf(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root, stderr=subprocess.DEVNULL)

            git("init", "-q")
            git("config", "user.name", "offline")
            git("config", "user.email", "offline@example.invalid")
            git("config", "core.autocrlf", "true")
            path = root / "sample.py"
            path.write_bytes(b"value = 1\r\n")
            git("add", "sample.py")
            git("commit", "-qm", "fixture")
            head = git("rev-parse", "HEAD").decode().strip()
            with patch.object(runtime, "BUSINESS_SHA", head):
                original = runtime.checkout_snapshot(root)
                path.write_bytes(b"value = 1\n")
                self.assertEqual(original, runtime.checkout_snapshot(root))
                path.write_bytes(b"value = 2\n")
                modified = runtime.checkout_snapshot(root)
                self.assertTrue(modified["dirty"])
                self.assertNotEqual(original["fingerprint"], modified["fingerprint"])
                git("add", "sample.py")
                staged = runtime.checkout_snapshot(root)
                self.assertNotEqual(staged["staged_diff_sha256"], modified["staged_diff_sha256"])
                (root / "new.py").write_text("new = True\n", encoding="utf-8")
                untracked = runtime.checkout_snapshot(root)
                self.assertEqual(untracked["untracked"], ["new.py"])
                self.assertIn("new.py", untracked["sources"])
                (root / ".env").write_text("synthetic=only", encoding="utf-8")
                with self.assertRaises(ValueError):
                    runtime.checkout_snapshot(root)


class Factor08R1BuildPlanDispatchTests(unittest.TestCase):
    """P0-1 regression: build_plan() must dispatch business-source checks strictly by mode."""

    def _run_plan(self, mode, *, snapshot=None, facts=None, checkout_exc=None):
        snap = snapshot or {"head": "a" * 40, "dirty": False, "fingerprint": "f" * 64}
        base_facts = {
            "head": "a" * 40,
            "origin_master": "a" * 40,
            "pinned_sources_verified": True,
            "business_sources_verified": False,
            "factor03_business_sources_verified": False,
            "factor08_business_sources_verified": False,
        }
        if facts is not None:
            base_facts = facts
        host_calls = []

        def fake_host(vhdx, temp, backup):
            host_calls.append((vhdx, temp, backup))
            return {"identity": {"volume": "vol", "device": 1, "inode": 2}}

        with (
            patch.object(
                runtime,
                "checkout_snapshot",
                side_effect=checkout_exc if checkout_exc is not None else (lambda *a, **kw: snap),
            ),
            patch("scripts.factor02_cpd_admission.repository_facts", return_value=base_facts),
            patch.object(runner.supervisor, "host_preflight", side_effect=fake_host),
            patch.object(
                runner.launcher,
                "physical_disks",
                return_value={"vhdx": "d1", "evidence": "d1", "fallback": "d2"},
            ),
            patch.object(runner.launcher, "validate_plan", return_value=None),
        ):
            return runner.build_plan(mode, Path("."), Path("v"), Path("f")), host_calls

    def test_f08_compare_admits_f08_true_even_when_f03_false_and_rejects_invalid(self):
        # Positive: real build_plan("factor08-compare", ...) with F03=False, F08=True
        plan, calls = self._run_plan(
            "factor08-compare",
            facts={
                "head": "a" * 40, "origin_master": "a" * 40,
                "pinned_sources_verified": True,
                "business_sources_verified": False,
                "factor03_business_sources_verified": False,
                "factor08_business_sources_verified": True,
            },
        )
        self.assertEqual(len(calls), 1)
        self.assertEqual(plan["execution_mode"], "factor08-compare")
        self.assertEqual(plan["resources"]["serial_apps"], 12)

        # Negative: F08=False & F03=True MUST reject before host_preflight
        bad_cases = [
            {
                "head": "a" * 40, "origin_master": "a" * 40,
                "pinned_sources_verified": True,
                "business_sources_verified": False,
                "factor03_business_sources_verified": True,
                "factor08_business_sources_verified": False,
            },
            # Missing factor08_business_sources_verified key
            {
                "head": "a" * 40, "origin_master": "a" * 40,
                "pinned_sources_verified": True,
                "business_sources_verified": True,
                "factor03_business_sources_verified": True,
            },
            # pinned_sources_verified=False
            {
                "head": "a" * 40, "origin_master": "a" * 40,
                "pinned_sources_verified": False,
                "business_sources_verified": False,
                "factor03_business_sources_verified": False,
                "factor08_business_sources_verified": True,
            },
            # HEAD != origin/master
            {
                "head": "a" * 40, "origin_master": "b" * 40,
                "pinned_sources_verified": True,
                "business_sources_verified": False,
                "factor03_business_sources_verified": False,
                "factor08_business_sources_verified": True,
            },
            # checkout head != facts head
            {
                "head": "c" * 40, "origin_master": "c" * 40,
                "pinned_sources_verified": True,
                "business_sources_verified": False,
                "factor03_business_sources_verified": False,
                "factor08_business_sources_verified": True,
            },
        ]
        for bad_facts in bad_cases:
            with patch.object(runner.supervisor, "host_preflight") as host_mock:
                with (
                    patch.object(
                        runtime,
                        "checkout_snapshot",
                        return_value={"head": "a" * 40, "dirty": False, "fingerprint": "f" * 64},
                    ),
                    patch(
                        "scripts.factor02_cpd_admission.repository_facts", return_value=bad_facts
                    ),
                ):
                    with self.assertRaisesRegex(ValueError, "^F02_CHECKOUT_IDENTITY$"):
                        runner.build_plan("factor08-compare", Path("."), Path("v"), Path("f"))
                host_mock.assert_not_called()

    def test_f03_to_f06_baseline_smoke_and_dirty_or_unauthorized_guards(self):
        # F03/04/05/06-compare reject F03=False even when F08=True
        for mode in (
            "factor03-compare", "factor04-compare", "factor05-compare", "factor06-compare",
        ):
            with patch.object(runner.supervisor, "host_preflight") as host_mock:
                with (
                    patch.object(
                        runtime,
                        "checkout_snapshot",
                        return_value={"head": "a" * 40, "dirty": False, "fingerprint": "f" * 64},
                    ),
                    patch(
                        "scripts.factor02_cpd_admission.repository_facts",
                        return_value={
                            "head": "a" * 40, "origin_master": "a" * 40,
                            "pinned_sources_verified": True,
                            "business_sources_verified": False,
                            "factor03_business_sources_verified": False,
                            "factor08_business_sources_verified": True,
                        },
                    ),
                ):
                    with self.assertRaisesRegex(ValueError, "^F02_CHECKOUT_IDENTITY$"):
                        runner.build_plan(mode, Path("."), Path("v"), Path("f"))
                host_mock.assert_not_called()

        # baseline rejects business_sources_verified=False even when F03=True and F08=True
        with patch.object(runner.supervisor, "host_preflight") as host_mock:
            with (
                patch.object(
                    runtime,
                    "checkout_snapshot",
                    return_value={"head": "a" * 40, "dirty": False, "fingerprint": "f" * 64},
                ),
                patch(
                    "scripts.factor02_cpd_admission.repository_facts",
                    return_value={
                        "head": "a" * 40, "origin_master": "a" * 40,
                        "pinned_sources_verified": True,
                        "business_sources_verified": False,
                        "factor03_business_sources_verified": True,
                        "factor08_business_sources_verified": True,
                    },
                ),
            ):
                with self.assertRaisesRegex(ValueError, "^F02_CHECKOUT_IDENTITY$"):
                    runner.build_plan("baseline", Path("."), Path("v"), Path("f"))
            host_mock.assert_not_called()

        # Dirty worktree rejected before host_preflight for factor08-compare
        with patch.object(runner.supervisor, "host_preflight") as host_mock:
            with patch.object(
                runtime,
                "checkout_snapshot",
                return_value={"head": "a" * 40, "dirty": True, "fingerprint": "f" * 64},
            ):
                with self.assertRaisesRegex(ValueError, "^F02_DIRTY_CHECKOUT$"):
                    runner.build_plan("factor08-compare", Path("."), Path("v"), Path("f"))
            host_mock.assert_not_called()

        # Unauthorized business file in checkout_snapshot rejected before host_preflight
        with patch.object(runner.supervisor, "host_preflight") as host_mock:
            with patch.object(
                runtime, "checkout_snapshot", side_effect=ValueError("F02_BUSINESS_SOURCE")
            ):
                with self.assertRaisesRegex(ValueError, "^F02_BUSINESS_SOURCE$"):
                    runner.build_plan("factor08-compare", Path("."), Path("v"), Path("f"))
            host_mock.assert_not_called()

        # smoke keeps dev workspace behavior (dirty allowed, no repository_facts call)
        with (
            patch.object(
                runtime,
                "checkout_snapshot",
                return_value={"head": "a" * 40, "dirty": True, "fingerprint": "f" * 64},
            ),
            patch(
                "scripts.factor02_cpd_admission.repository_facts",
                side_effect=AssertionError("smoke must not call repository_facts"),
            ),
            patch.object(
                runner.supervisor,
                "host_preflight",
                return_value={"identity": {"volume": "vol", "device": 1, "inode": 2}},
            ),
            patch.object(
                runner.launcher,
                "physical_disks",
                return_value={"vhdx": "d1", "evidence": "d1", "fallback": "d2"},
            ),
            patch.object(runner.launcher, "validate_plan", return_value=None),
        ):
            smoke_plan = runner.build_plan("smoke", Path("."), Path("v"), Path("f"))
            self.assertEqual(smoke_plan["execution_mode"], "smoke")
            self.assertEqual(smoke_plan["resources"]["serial_apps"], 1)


if __name__ == "__main__":
    unittest.main()
