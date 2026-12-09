"""Unit tests for FACTOR-03 minimal paired comparison mode (factor03-compare)."""

import json
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from scripts import factor02_measurement as measurement
from scripts import factor02_runtime_contract as runtime
from scripts import factor02_wave_launcher as launcher


class Factor03CompareModeTests(unittest.TestCase):
    def _sample_config(self, tmp: Path, *, arm_index=1, scale="Small", opt_mode="OFF"):
        wave_id = str(uuid4())
        run_id = str(uuid4())
        candidate_sha = "a" * 40
        cfg = dict(
            wave_id=wave_id,
            run_id=run_id,
            business_sha=candidate_sha,
            harness_sha=candidate_sha,
            app_id="1" * 64,
            pg_id="2" * 64,
            app_image=runtime.CANDIDATE_POLICY["APP"],
            pg_image=runtime.CANDIDATE_POLICY["PG"],
            scale=scale,
            arm_index=arm_index,
            output_name=f"arm-{arm_index}.json",
            lease_name=f"lease-{arm_index}.json",
            marker=wave_id,
            system_identifier="987654321",
            identity_host_dir=str(tmp / "private" / f"identity-{arm_index}"),
            source_host_dir=str(tmp / "src"),
            evidence_host_dir=str(tmp / "evidence"),
            pg_volume="factor02-" + "b" * 32,
            hard_deadline_epoch=time.time() + 2700,
            secret_host_dir=str(tmp / "private" / "secrets"),
            physical_disks=["c" * 64, "d" * 64, "e" * 64],
            vhdx=str(tmp / "docker.vhdx"),
            execution_mode="factor03-compare",
            source_fingerprint="f" * 64,
            optimization_mode=opt_mode,
        )
        return cfg

    def test_schedule_order_matches_fixed_12_arm_balanced_pairs(self):
        self.assertEqual(len(launcher.FACTOR03_ARMS), 12)
        self.assertEqual(
            launcher.FACTOR03_ARMS,
            (
                ("Small", "OFF"),
                ("Small", "ON"),
                ("Small", "ON"),
                ("Small", "OFF"),
                ("Small", "OFF"),
                ("Small", "ON"),
                ("Medium", "ON"),
                ("Medium", "OFF"),
                ("Medium", "OFF"),
                ("Medium", "ON"),
                ("Medium", "ON"),
                ("Medium", "OFF"),
            ),
        )

    def test_identity_command_and_environment_bind_candidate_sha_and_opt_mode(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            for arm_index, scale, opt_mode, expected_env in (
                (1, "Small", "OFF", "false"),
                (10, "Medium", "ON", "true"),
                (12, "Medium", "OFF", "false"),
            ):
                cfg = self._sample_config(tmp, arm_index=arm_index, scale=scale, opt_mode=opt_mode)
                ident = runtime.identity_from_config(cfg).values()
                self.assertEqual(ident["execution_mode"], "factor03-compare")
                self.assertEqual(ident["optimization_mode"], opt_mode)
                self.assertEqual(ident["business_sha"], cfg["harness_sha"])
                self.assertNotEqual(ident["business_sha"], runtime.BUSINESS_SHA)

                cmd = runtime.command(cfg)
                self.assertIn("--source-verify-opt", cmd)
                self.assertEqual(cmd[cmd.index("--source-verify-opt") + 1], opt_mode)
                self.assertEqual(cmd[cmd.index("--implementation-sha") + 1], cfg["business_sha"])
                self.assertEqual(
                    cmd[cmd.index("--supervisor-lease") + 1], f"/evidence/lease-{arm_index}.json"
                )

                env = runtime.app_environment(cfg)
                self.assertEqual(env["SOURCE_VERIFY_OPTIMIZATION_ENABLED"], expected_env)
                for flag in measurement.FLAGS:
                    self.assertEqual(env[flag.upper()], "false")

    def test_baseline_still_rejects_lease_10_and_non_frozen_business_sha(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            cfg = self._sample_config(tmp, arm_index=10, scale="Medium", opt_mode="ON")
            cfg["execution_mode"] = "baseline"
            cfg.pop("optimization_mode")
            with self.assertRaisesRegex(ValueError, "^F02_LEASE_PATH$"):
                runtime.command(cfg)
            bad_ident = runtime.identity_from_config(
                self._sample_config(tmp, arm_index=1, scale="Small", opt_mode="OFF")
            ).values()
            bad_ident["execution_mode"] = "baseline"
            bad_ident.pop("optimization_mode")
            with self.assertRaisesRegex(ValueError, "^F02_EXECUTION_IDENTITY$"):
                runtime.validate_identity(bad_ident)

    def test_configure_validates_source_verify_opt_and_env_agreement(self):
        base_args = dict(
            optimized=False,
            biz03_once=False,
            profile=False,
            candidate_diagnostics=False,
            phase_file=None,
            implementation_sha="a" * 40,
            stocks=50,
            months=1,
            arm="baseline",
            run_id=str(uuid4()),
            supervisor_lease=Path("/evidence/lease-1.json"),
            source_verify_opt="ON",
        )
        env = {"SOURCE_VERIFY_OPTIMIZATION_ENABLED": "true"}
        flags = measurement.configure(SimpleNamespace(**base_args), env)
        self.assertEqual(flags, dict.fromkeys(measurement.FLAGS, False))

        # Mismatched env vs CLI fails closed
        with self.assertRaisesRegex(ValueError, "^F02_EXECUTION_CONFIG$"):
            measurement.configure(
                SimpleNamespace(**base_args), {"SOURCE_VERIFY_OPTIMIZATION_ENABLED": "false"}
            )

        # Without --source-verify-opt, historical frozen BASE is still strictly enforced
        legacy_args = dict(base_args, source_verify_opt=None)
        with self.assertRaisesRegex(ValueError, "^F02_BUSINESS_BASE$"):
            measurement.configure(SimpleNamespace(**legacy_args), {})

    def test_checkout_snapshot_allowlist_permits_only_factor03_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("ok\n", encoding="utf-8")

            def fake_run(cmd, **_kwargs):
                if "diff" in cmd and "--name-only" in cmd:
                    return SimpleNamespace(
                        returncode=0,
                        stdout=(
                            b"backend/app/services/calculation_policy.py\n"
                            b"backend/app/core/config.py\n"
                        ),
                    )
                if "ls-files" in cmd and "--cached" in cmd:
                    return SimpleNamespace(returncode=0, stdout=b"README.md\0")
                if "ls-files" in cmd:
                    return SimpleNamespace(returncode=0, stdout=b"")
                if "rev-parse" in cmd:
                    return SimpleNamespace(returncode=0, stdout=b"a" * 40 + b"\n")
                return SimpleNamespace(returncode=0, stdout=b"")

            with patch.object(runtime.subprocess, "run", side_effect=fake_run):
                # Default (smoke/baseline) rejects ANY backend diff
                with self.assertRaisesRegex(ValueError, "^F02_BUSINESS_SOURCE$"):
                    runtime.checkout_snapshot(root)
                # FACTOR-03 allowlist permits only the 4 approved backend files
                snap = runtime.checkout_snapshot(root, allow_factor03_business=True)
                self.assertEqual(snap["head"], "a" * 40)

            # Unauthorized backend file (e.g., factor engine) is strictly rejected even in FACTOR-03
            def fake_run_unauthorized(cmd, **_kwargs):
                if "diff" in cmd and "--name-only" in cmd:
                    return SimpleNamespace(
                        returncode=0,
                        stdout=b"backend/app/services/factors/engine.py\n",
                    )
                return fake_run(cmd)

            with patch.object(runtime.subprocess, "run", side_effect=fake_run_unauthorized):
                with self.assertRaisesRegex(ValueError, "^F02_BUSINESS_SOURCE$"):
                    runtime.checkout_snapshot(root, allow_factor03_business=True)

    def test_verify_result_equivalence_checks_small_off_vs_on_and_medium_off_vs_on(self):
        with tempfile.TemporaryDirectory() as directory:
            ev = Path(directory)
            base_report = dict(
                dataset_sha256="1" * 64,
                raw_snapshot={"stock_daily": {"rows": 33250, "sha256": "2" * 64}},
                raw_daily_rows=33250,
                windows={"request_start": "2025-01-01"},
                tables={"stock_factor_daily": "3" * 64},
                root_row_counts={"stock_factor_daily": 1000},
            )
            # Arm 1 (Small OFF) .. Arm 5 written identically
            for idx in range(1, 6):
                (ev / f"arm-{idx}.json").write_text(json.dumps(base_report), encoding="utf-8")
            # Arm 6 (Small ON) identical -> PASS
            launcher.verify_result_equivalence(
                dict(execution_mode="factor03-compare", arm_index=6), ev, dict(base_report)
            )
            # Arm 6 (Small ON) with any table drift -> REJECT
            drifted = dict(base_report, tables={"stock_factor_daily": "9" * 64})
            with self.assertRaisesRegex(ValueError, "^F02_OUTPUT_EQUIVALENCE$"):
                launcher.verify_result_equivalence(
                    dict(execution_mode="factor03-compare", arm_index=6), ev, drifted
                )
            # Arm 7 (Medium ON) starts a fresh scale group (arms 7..12), not compared to Small
            med_report = dict(
                base_report, raw_daily_rows=105900, tables={"stock_factor_daily": "7" * 64}
            )
            launcher.verify_result_equivalence(
                dict(execution_mode="factor03-compare", arm_index=7), ev, med_report
            )
            (ev / "arm-7.json").write_text(json.dumps(med_report), encoding="utf-8")
            # Arm 8 (Medium OFF) compared against Arm 7 (Medium ON)
            launcher.verify_result_equivalence(
                dict(execution_mode="factor03-compare", arm_index=8), ev, dict(med_report)
            )
            with self.assertRaisesRegex(ValueError, "^F02_OUTPUT_EQUIVALENCE$"):
                launcher.verify_result_equivalence(
                    dict(execution_mode="factor03-compare", arm_index=8),
                    ev,
                    dict(med_report, root_row_counts={"stock_factor_daily": 999}),
                )

    def test_validate_plan_accepts_factor03_compare_12_apps_and_rejects_wrong_count(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            src = tmp / "repo"
            src.mkdir()
            wave_id = str(uuid4())
            cand_sha = "a" * 40
            checkout_body = dict(
                head=cand_sha,
                sources={},
                staged_diff_sha256="0" * 64,
                unstaged_diff_sha256="0" * 64,
                untracked=[],
                dirty=False,
            )
            checkout = dict(checkout_body, fingerprint=runtime.digest(checkout_body))
            plan = dict(
                schema="factor02.execution-plan.v1",
                execution_mode="factor03-compare",
                wave_id=wave_id,
                business_sha=cand_sha,
                harness_sha=cand_sha,
                checkout=checkout,
                policy_sha256=runtime.policy_identity(),
                budget_seconds=28800,
                resources=dict(
                    pg=1,
                    volumes=1,
                    serial_apps=12,
                    concurrent_containers=2,
                    new_networks=0,
                    new_images=0,
                ),
                expires_epoch=time.time() + 28000,
                source=str(src),
                evidence=str(tmp / "repo.codex_tmp" / wave_id),
                private=str(tmp / "repo.codex_tmp" / "factor02_private" / wave_id),
                fallback=str(tmp / "fallback" / wave_id),
                vhdx=str(tmp / "vhdx" / "docker.vhdx"),
                vhdx_identity=dict(volume="v", device=1, inode=2),
                physical_disks=["1" * 64, "2" * 64, "3" * 64],
            )
            launcher.validate_plan(plan)

            bad = dict(plan, resources=dict(plan["resources"], serial_apps=9))
            with self.assertRaisesRegex(ValueError, "^F02_AUTHORIZATION_SCOPE$"):
                launcher.validate_plan(bad)

            dirty_body = dict(checkout_body, dirty=True)
            dirty_plan = dict(
                plan, checkout=dict(dirty_body, fingerprint=runtime.digest(dirty_body))
            )
            with self.assertRaisesRegex(ValueError, "^F02_CHECKOUT_IDENTITY$"):
                launcher.validate_plan(dirty_plan)


if __name__ == "__main__":
    unittest.main()
