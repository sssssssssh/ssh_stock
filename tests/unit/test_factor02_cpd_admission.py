"""Offline review fixtures are not real leases or execution authorizations."""

import ast
import copy
import hashlib
import json
import re
import subprocess
import tempfile
import time
import unittest
from functools import lru_cache
from pathlib import Path
from unittest.mock import Mock, patch

from scripts import factor02_measurement as measurement

SHA = "1" * 40
APP = "2" * 64
PG = "3" * 64
RUN = "00000000-0000-4000-8000-000000000001"
NOW = 1000.0


def lease():
    # In-memory fixture only; never written to a lease file or handed to a runner.
    return dict(state="ADMITTED", run_id=RUN, business_sha=measurement.BASE,
                harness_sha=SHA, app_id=APP, pg_id=PG, observed_epoch=NOW,
                hard_deadline_epoch=NOW + 100)


@lru_cache(maxsize=1)
def historical_reader():
    # Preserve the old contract against its real historical blob, never current code.
    raw = subprocess.check_output(["git", "show",
        "25e01c806f591f2e84bb5b96a39466128b6724ab:scripts/factor02_measurement.py"], timeout=5)
    if hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest() != (
            "c3c0e620825c8cdd0e0ab822687f89b6be65044e97166adf05eb2d60b61319e2"):
        raise ValueError("HISTORICAL_BLOB_MISMATCH")
    tree = ast.parse(raw.decode("utf-8"))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "verify_lease")
    namespace = dict(Path=Path, json=json, re=re, time=time.time, BASE=measurement.BASE,
                     require=measurement.require)
    exec(compile(ast.Module(body=[node], type_ignores=[]), "historical-reader", "exec"), namespace)
    return namespace["verify_lease"], namespace


def legacy_read(value):
    path = Mock()
    path.is_symlink.return_value = False
    path.is_file.return_value = True
    path.stat.return_value.st_size = 1000
    path.read_text.return_value = json.dumps(value)
    reader, namespace = historical_reader()
    with patch.dict(namespace, Path=Mock(return_value=path)):
        return reader("OFFLINE_ONLY", RUN, now=lambda: NOW)


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        from scripts import factor02_cpd_admission as c

        self.c = c
        self.expected = dict(harness_sha=SHA, run_id=RUN, app_id=APP, pg_id=PG,
                             marker=RUN, system_identifier="123456789", volume_id="owned-new",
                             database="f02_" + "4" * 32 + "_test", oid=100,
                             executor_sha256=c.EXECUTOR_SHA256)
        self.allowlist = dict(c.TASK_IMAGE_CANDIDATES)
        self.facts = dict(
            sampled_epoch=NOW,
            git=dict(head=SHA, origin_master=SHA, github_master=SHA, dirty_paths=[],
                     pinned_sources_verified=True, business_sources_verified=True,
                     migration_chain_verified=True),
            images={role: dict(digest=digest, os="linux", architecture="amd64",
                               launch_config_verified=True, user_verified=True,
                               health_requirement_verified=True)
                    for role, digest in self.allowlist.items()},
            database=dict(pg_id=PG, marker=RUN, system_identifier="123456789",
                          volume_id="owned-new", name=self.expected["database"], oid=100,
                          owner="factor02_owner", version=17, current=c.MIGRATION_HEAD,
                          heads=[c.MIGRATION_HEAD], purpose="SYNTHETIC_OWNED",
                          new_exclusive_volume=True),
            fallback=dict(vhdx_disk="physical-a", evidence_disk="physical-a",
                          fallback_disk="physical-b", free_bytes=2**31,
                          readback_verified=True),
            executor=dict(entrypoint="scripts.business_recalc_measure:main",
                          worker="app.services.job_worker:execute_claimed_job",
                          sha256=c.EXECUTOR_SHA256, run_id=RUN),
            lease=lease(), collect={name: 1 for name in c.COLLECT_FIELDS})
        self.facts["lease"].update(app_image=self.allowlist["APP"],
                                   pg_image=self.allowlist["PG"])
        self.facts["collect"].update(
            identity={"volume": "disk-volume", "device": 1, "inode": 2},
            app_oom=False, pg_oom=False, runner_alive=True, supervisor_alive=True,
            cancel_requested=False, job_running=False, root_started=None,
            app_cpu_percent="0.0%", pg_cpu_percent="0.0%")
        self.facts["collect"].update(sampled=NOW, host_ram_free=12 * 1024**3,
                                     host_free=50 * 1024**3, docker_ram=10 * 1024**3,
                                     docker_cpus=4, evidence_free=10 * 1024**3,
                                     fallback_free=2 * 1024**3, pg_fs_free=10 * 1024**3)
        self.facts["resource_guard"] = dict(scale="Smoke", wave_started=NOW - 100,
                                           arm_started=NOW - 1, observed_monotonic=NOW,
                                           wave_growth_start=copy.deepcopy(self.facts["collect"]))

    def review(self, allowlist=True):
        return self.c.review(self.facts, self.expected, now=NOW,
                             image_allowlist=self.allowlist if allowlist else None)

    def reject(self, code, allowlist=True):
        # Observe side effects through the actual standard-library boundaries.
        worker = Mock()
        with (
            patch("subprocess.Popen", side_effect=AssertionError("NO_EXEC")) as process,
            patch("socket.socket", side_effect=AssertionError("NO_CONNECT")) as network,
            patch("pathlib.Path.write_bytes", side_effect=AssertionError("NO_WRITE")) as write,
            patch.dict("sys.modules", {"app.services.job_worker": worker}),
        ):
            result = self.review(allowlist)
        self.assertEqual(result["status"], "HOLD")
        self.assertIn(code, result["reasons"])
        self.assertFalse(result["execution_authorized"])
        process.assert_not_called()
        network.assert_not_called()
        write.assert_not_called()
        worker.execute_claimed_job.assert_not_called()
        self.assertEqual(result["business_entry_calls"], 0)
        self.assertEqual(result["business_root_runs"], 0)
        self.assertEqual(result["new_resources"], 0)
        self.assertEqual(result["valid_samples"], 0)

    def test_static_fixture_match_never_authorizes_execution(self):
        result = self.review()
        self.assertEqual(result["status"], "STATIC_CONDITIONS_MATCH")
        self.assertFalse(result["execution_authorized"])
        self.assertFalse(result["runtime_verified"])

    def test_git_mismatch(self):
        self.facts["git"]["github_master"] = "5" * 40
        self.reject("GIT_IDENTITY")

    def test_dirty_worktree(self):
        self.facts["git"]["dirty_paths"] = ["unapproved.py"]
        self.reject("GIT_WORKTREE")

    def test_frozen_business_and_pinned_source_changes_reject(self):
        for field in ("pinned_sources_verified", "business_sources_verified"):
            with self.subTest(field=field):
                self.facts["git"][field] = False
                self.reject("GIT_IDENTITY")
                self.facts["git"][field] = True

    def test_image_digest_mismatch(self):
        self.facts["images"]["APP"]["digest"] = "sha256:" + "5" * 64
        self.reject("IMAGE_IDENTITY")

    def test_no_authoritative_allowlist(self):
        self.reject("IMAGE_AUTHORITY_MISSING", allowlist=False)

    def test_database_identity(self):
        self.facts["database"]["system_identifier"] = "999"
        self.reject("DATABASE_IDENTITY")

    def test_migration_mismatch(self):
        self.facts["database"]["current"] = "0057"
        self.reject("DATABASE_MIGRATION")

    def test_database_not_synthetic(self):
        self.facts["database"]["purpose"] = "EXISTING"
        self.reject("DATABASE_ISOLATION")

    def test_missing_fallback(self):
        del self.facts["fallback"]
        self.reject("FALLBACK_PHYSICAL")

    def test_same_physical_disk(self):
        self.facts["fallback"]["fallback_disk"] = "physical-a"
        self.reject("FALLBACK_PHYSICAL")

    def test_executor_missing(self):
        del self.facts["executor"]["entrypoint"]
        self.reject("EXECUTOR_BINDING")

    def test_lease_missing(self):
        del self.facts["lease"]
        self.reject("LEASE_STATE")

    def test_lease_revoked(self):
        self.facts["lease"]["state"] = "REVOKED"
        self.reject("LEASE_STATE")

    def test_lease_expired(self):
        self.facts["lease"]["observed_epoch"] = NOW - 10.001
        self.reject("LEASE_FRESHNESS")

    def test_container_identity_mismatch(self):
        for field in ("app_id", "pg_id"):
            with self.subTest(field=field):
                self.facts["lease"][field] = "5" * 64
                self.reject("LEASE_BINDING")
                self.facts["lease"][field] = self.expected[field]

    def test_collect_missing_field(self):
        del self.facts["collect"]["app_rss"]
        self.reject("COLLECT_INCOMPLETE")

    def test_business_and_harness_sha_mismatch(self):
        for field in ("business_sha", "harness_sha"):
            with self.subTest(field=field):
                original = self.facts["lease"][field]
                self.facts["lease"][field] = "5" * 40
                self.reject("LEASE_BINDING")
                self.facts["lease"][field] = original

    def test_run_id_mismatch(self):
        self.facts["lease"]["run_id"] = "00000000-0000-4000-8000-000000000002"
        self.reject("LEASE_BINDING")

    def test_legacy_reader_format_checks_are_not_exact_identity_binding(self):
        for field, value in (("harness_sha", "5" * 40), ("app_id", "5" * 64),
                             ("pg_id", "5" * 64)):
            with self.subTest(field=field):
                altered = copy.deepcopy(self.facts["lease"])
                altered[field] = value
                self.assertEqual(legacy_read(altered)[field], value)
                self.facts["lease"] = altered
                self.reject("LEASE_BINDING")

    def test_missing_image_configuration_is_not_digest_approval(self):
        del self.facts["images"]["APP"]["user_verified"]
        self.reject("IMAGE_CONFIGURATION")

    def test_future_nan_and_boolean_timestamps_reject(self):
        for value in (NOW + 1, float("nan"), float("inf"), True):
            with self.subTest(value=repr(value)):
                self.facts["lease"]["observed_epoch"] = value
                self.reject("LEASE_FRESHNESS")

    def test_expired_deadline_and_image_binding_reject(self):
        self.facts["lease"]["hard_deadline_epoch"] = NOW
        self.reject("LEASE_FRESHNESS")
        self.facts["lease"]["hard_deadline_epoch"] = NOW + 100
        self.facts["lease"]["app_image"] = "sha256:" + "0" * 64
        self.reject("LEASE_BINDING")

    def test_snapshot_freshness_and_unknown_metrics_fail_closed(self):
        self.facts["sampled_epoch"] = NOW - 11
        self.reject("SNAPSHOT_FRESHNESS")
        self.facts["sampled_epoch"] = NOW
        self.facts["collect"]["app_rss"] = None
        self.reject("COLLECT_INCOMPLETE")

    def test_no_raw_input_or_exception_in_result(self):
        self.facts["lease"] = {"state": "secret-sentinel"}
        result = self.review()
        self.assertNotIn("secret-sentinel", json.dumps(result))

    def test_existing_resource_floors_are_not_bypassed(self):
        for field, value in (("host_ram_free", 9 * 1024**3),
                             ("host_free", 19 * 1024**3),
                             ("app_rss", 3 * 1024**3), ("docker_cpus", 3)):
            with self.subTest(field=field):
                original = self.facts["collect"][field]
                self.facts["collect"][field] = value
                self.reject("RESOURCE_GUARD_REJECTED")
                self.facts["collect"][field] = original

    def test_original_wave_growth_limit_is_reused(self):
        self.facts["collect"]["logical"] = 8 * 1024**3 + 1
        self.reject("RESOURCE_GUARD_REJECTED")

    def test_malformed_input_and_extreme_numbers_are_safe(self):
        self.expected["marker"] = []
        result = self.review()
        self.assertEqual(result["status"], "HOLD")
        self.assertFalse(result["execution_authorized"])
        self.assertFalse(self.c.finite(10**10000))

    def test_every_collect_field_is_required(self):
        for field in self.c.COLLECT_FIELDS:
            with self.subTest(field=field):
                value = self.facts["collect"].pop(field)
                self.reject("COLLECT_INCOMPLETE")
                self.facts["collect"][field] = value

    def test_path_escape_and_link_are_rejected_without_reading(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with self.assertRaisesRegex(ValueError, "CPD_PATH"):
                self.c.read_regular(root, "../outside")
            target = root / "normal.json"
            target.write_bytes(b"{}")
            with patch.object(Path, "lstat") as metadata, \
                    patch.object(Path, "read_bytes") as read:
                metadata.return_value.st_mode = 0o100644
                metadata.return_value.st_file_attributes = 0x400
                with self.assertRaisesRegex(ValueError, "CPD_PATH"):
                    self.c.read_regular(root, "normal.json")
                read.assert_not_called()

    def test_cli_malformed_input_stays_safe_and_non_authorizing(self):
        from contextlib import redirect_stdout
        from io import StringIO

        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "input.json"
            path.write_text('{"secret-sentinel":', encoding="utf-8")
            output = StringIO()
            with patch("sys.argv", ["audit", "--facts", str(path), "--expected", str(path)]), \
                    redirect_stdout(output):
                self.assertEqual(self.c.main(), 2)
            self.assertNotIn("secret-sentinel", output.getvalue())
            self.assertFalse(json.loads(output.getvalue())["execution_authorized"])

    def test_cli_cannot_promote_supplied_image_approval(self):
        from contextlib import redirect_stdout
        from io import StringIO

        with tempfile.TemporaryDirectory() as temporary:
            facts, expected = Path(temporary) / "facts.json", Path(temporary) / "expected.json"
            self.facts["image_allowlist"] = self.allowlist
            facts.write_text(json.dumps(self.facts), encoding="utf-8")
            expected.write_text(json.dumps(self.expected), encoding="utf-8")
            output = StringIO()
            with patch("sys.argv", ["audit", "--facts", str(facts), "--expected", str(expected)]), \
                    patch.object(self.c, "repository_facts", return_value=self.facts["git"]), \
                    patch.object(self.c.time, "time", return_value=NOW), redirect_stdout(output):
                self.assertEqual(self.c.main(), 2)
            self.assertIn("IMAGE_AUTHORITY_MISSING", json.loads(output.getvalue())["reasons"])


if __name__ == "__main__":
    unittest.main()
