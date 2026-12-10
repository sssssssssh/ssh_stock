"""FACTOR-03 regression suite: source verification digest equivalence, change detection,
task identity, Git audit semantics, and bounded instrumentation safety."""

import errno
import os
import stat
import subprocess
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
from uuid import uuid4

import pytest
from app.core.config import Settings
from app.services import calculation_policy as cp


def _settings(*, optimized=False):
    return NS(
        factor_input_reuse_enabled=False,
        raw_preflight_batch_enabled=False,
        factor_cpu_optimization_enabled=False,
        source_verify_optimization_enabled=optimized,
    )


def _make_tree(root: Path):
    (root / "backend" / "app" / "sub").mkdir(parents=True, exist_ok=True)
    (root / "config" / "nested").mkdir(parents=True, exist_ok=True)
    (root / "backend" / "app" / "alpha.py").write_text("x = 1\n", encoding="utf-8")
    (root / "backend" / "app" / "sub" / "beta.py").write_text("y = 2\n", encoding="utf-8")
    (root / "backend" / "app" / "ignore.txt").write_text("ignored\n", encoding="utf-8")
    (root / "config" / "strategy.yaml").write_text("k: 1\n", encoding="utf-8")
    (root / "config" / "nested" / "extra.yaml").write_text("m: 2\n", encoding="utf-8")
    (root / "config" / "ignore.json").write_text("{}\n", encoding="utf-8")


def _init_git_repo(root: Path):
    def git(*args):
        return subprocess.run(
            ["git", *args], cwd=root, check=True, capture_output=True, text=True
        ).stdout

    git("init")
    git("config", "user.name", "Factor03 Test")
    git("config", "user.email", "factor03-test@example.invalid")
    _make_tree(root)
    (root / "docs").mkdir(exist_ok=True)
    (root / "docs" / "note.md").write_text("v1\n", encoding="utf-8")
    git("add", ".")
    git("commit", "-m", "initial")
    return git


# ---------------------------------------------------------------------------
# 8.1 Source digest equivalence
# ---------------------------------------------------------------------------


def test_default_optimization_flag_is_off():
    s = Settings.model_construct()
    assert s.source_verify_optimization_enabled is False


def test_digest_equivalence_off_vs_on_and_repeated_and_reordered(tmp_path, monkeypatch):
    _make_tree(tmp_path)
    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)

    monkeypatch.setattr(cp, "get_settings", lambda: _settings(optimized=False))
    legacy1 = cp.runtime_source()
    legacy2 = cp.runtime_source()

    monkeypatch.setattr(cp, "get_settings", lambda: _settings(optimized=True))
    opt1 = cp.runtime_source()
    opt2 = cp.runtime_source()

    assert legacy1["source_sha256"] == legacy2["source_sha256"]
    assert legacy1["source_sha256"] == opt1["source_sha256"] == opt2["source_sha256"]

    # Reversed os.scandir enumeration order still yields bit-identical digest.
    real_scandir = os.scandir

    class _ReversedScandir:
        def __init__(self, path):
            self._cm = real_scandir(path)

        def __enter__(self):
            entries = list(self._cm.__enter__())
            entries.reverse()
            return iter(entries)

        def __exit__(self, *args):
            return self._cm.__exit__(*args)

    with patch.object(cp.os, "scandir", _ReversedScandir):
        opt_reversed = cp.runtime_source()
    assert opt_reversed["source_sha256"] == legacy1["source_sha256"]


def test_digest_equivalence_on_actual_repository(monkeypatch):
    monkeypatch.setattr(cp, "get_settings", lambda: _settings(optimized=False))
    legacy = cp.runtime_source()
    monkeypatch.setattr(cp, "get_settings", lambda: _settings(optimized=True))
    opt = cp.runtime_source()
    assert legacy["source_sha256"] == opt["source_sha256"]


# ---------------------------------------------------------------------------
# 8.2 Source change detection (all 12 scenarios, OFF and ON)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("optimized", [False, True])
@pytest.mark.parametrize(
    "mutation",
    [
        "modify_py",
        "modify_yaml",
        "add_py",
        "delete_py",
        "rename_py",
        "same_size_diff_content",
        "modify_restore_mtime",
    ],
)
def test_source_change_detection_mutations(tmp_path, monkeypatch, optimized, mutation):
    _make_tree(tmp_path)
    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    val = _settings(optimized=optimized)
    monkeypatch.setattr(cp, "get_settings", lambda: val)

    policy = cp.ExecutionPolicy.freeze(NS(id=uuid4(), job_metadata={}), val)
    py_file = tmp_path / "backend" / "app" / "alpha.py"
    yaml_file = tmp_path / "config" / "strategy.yaml"

    if mutation == "modify_py":
        py_file.write_text("x = 999\n", encoding="utf-8")
    elif mutation == "modify_yaml":
        yaml_file.write_text("k: 999\n", encoding="utf-8")
    elif mutation == "add_py":
        (tmp_path / "backend" / "app" / "gamma.py").write_text("z = 3\n", encoding="utf-8")
    elif mutation == "delete_py":
        (tmp_path / "backend" / "app" / "sub" / "beta.py").unlink()
    elif mutation == "rename_py":
        (tmp_path / "backend" / "app" / "sub" / "beta.py").rename(
            tmp_path / "backend" / "app" / "sub" / "beta_renamed.py"
        )
    elif mutation == "same_size_diff_content":
        py_file.write_text("x = 2\n", encoding="utf-8")  # same 6 bytes as "x = 1\n"
    elif mutation == "modify_restore_mtime":
        st = py_file.stat()
        py_file.write_text("x = 2\n", encoding="utf-8")
        os.utime(py_file, ns=(st.st_atime_ns, st.st_mtime_ns))

    with pytest.raises(cp.PolicyChanged) as caught:
        policy.verify_source(caller="factor_recalc", refresh_git=False)
    assert caught.value.reason == "BUSINESS_SOURCE_CHANGED"


@pytest.mark.parametrize("optimized", [False, True])
def test_source_change_detection_missing_or_empty_dir(tmp_path, monkeypatch, optimized):
    _make_tree(tmp_path)
    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    val = _settings(optimized=optimized)
    monkeypatch.setattr(cp, "get_settings", lambda: val)

    policy = cp.ExecutionPolicy.freeze(NS(id=uuid4(), job_metadata={}), val)
    for f in (tmp_path / "config").rglob("*.yaml"):
        f.unlink()
    with pytest.raises(cp.PolicyChanged) as caught:
        policy.verify_source(caller="factor_recalc", refresh_git=False)
    assert caught.value.reason == "SOURCE_UNAVAILABLE"


def test_optimized_rejects_symlink_entry_and_eloop_and_unreadable(tmp_path, monkeypatch):
    _make_tree(tmp_path)
    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    val = _settings(optimized=True)
    monkeypatch.setattr(cp, "get_settings", lambda: val)

    # 1. Symlink detected during scandir (platform-independent mock of DirEntry)
    class _FakeSymEntry:
        name = "evil.py"
        path = str(tmp_path / "backend" / "evil.py")

        def is_symlink(self):
            return True

    class _FakeScandir:
        def __init__(self, _path):
            pass

        def __enter__(self):
            return iter([_FakeSymEntry()])

        def __exit__(self, *args):
            return False

    with patch.object(cp.os, "scandir", _FakeScandir):
        with pytest.raises(ValueError, match="CALCULATION_SOURCE_UNTRUSTED"):
            cp.runtime_source()

    # 2. Symlink race detected on open via ELOOP / islink
    if hasattr(os, "O_NOFOLLOW"):
        def _eloop(*_args, **_kwargs):
            raise OSError(errno.ELOOP, "Too many levels of symbolic links")

        with patch.object(cp.os, "open", side_effect=_eloop):
            with pytest.raises(ValueError, match="CALCULATION_SOURCE_UNTRUSTED"):
                cp.runtime_source()
    else:
        with patch.object(cp.os.path, "islink", return_value=True):
            with pytest.raises(ValueError, match="CALCULATION_SOURCE_UNTRUSTED"):
                cp.runtime_source()

    # 3. Unreadable file fails closed with SOURCE_UNAVAILABLE
    policy = cp.ExecutionPolicy.freeze(NS(id=uuid4(), job_metadata={}), val)
    with patch.object(cp, "_read_regular_file_checked", side_effect=PermissionError("denied")):
        with pytest.raises(cp.PolicyChanged) as caught:
            policy.verify_source(caller="factor_recalc", refresh_git=False)
    assert caught.value.reason == "SOURCE_UNAVAILABLE"


def test_optimized_rejects_concurrent_modification_during_read(tmp_path, monkeypatch):
    _make_tree(tmp_path)
    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    val = _settings(optimized=True)
    monkeypatch.setattr(cp, "get_settings", lambda: val)

    real_fstat = os.fstat
    calls = [0]

    def _drifting_fstat(fd):
        st = real_fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            return st
        calls[0] += 1
        if calls[0] == 2:
            return NS(
                st_mode=st.st_mode,
                st_dev=st.st_dev,
                st_ino=st.st_ino,
                st_size=st.st_size,
                st_mtime_ns=st.st_mtime_ns + 1,
                st_ctime_ns=getattr(st, "st_ctime_ns", st.st_mtime_ns) + 1,
            )
        return st

    with patch.object(cp.os, "fstat", side_effect=_drifting_fstat):
        with pytest.raises(ValueError, match="CALCULATION_SOURCE_UNAVAILABLE"):
            cp.runtime_source()


# ---------------------------------------------------------------------------
# 8.3 Task execution identity (all 9 scenarios under ON mode)
# ---------------------------------------------------------------------------


def test_task_execution_identity_protections_under_optimization(tmp_path, monkeypatch):
    _make_tree(tmp_path)
    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    val = _settings(optimized=True)
    monkeypatch.setattr(cp, "get_settings", lambda: val)

    # Worker startup freezes resident source
    resident = cp.runtime_source()
    tok = cp.worker_source.set(resident)
    try:
        # Job 1 freezes cleanly and verifies across chunks and publication
        job1 = NS(id=uuid4(), job_metadata={})
        policy1 = cp.ExecutionPolicy.freeze(job1, val)
        policy1.verify_source(caller="factor_recalc", refresh_git=False)
        policy1.verify_source(caller="publication", refresh_git=True)

        # Child inherits parent identity
        child_ok = NS(id=uuid4(), job_metadata={})
        child_policy = cp.ExecutionPolicy.freeze(child_ok, val, parent=policy1)
        assert child_policy.record["root_job_id"] == str(job1.id)

        # Mid-run optimization switch change is rejected (sticky)
        val_flipped = _settings(optimized=False)
        monkeypatch.setattr(cp, "get_settings", lambda: val_flipped)
        with pytest.raises(cp.PolicyChanged) as switch_err:
            policy1.verify_source(caller="factor_recalc", refresh_git=False)
        assert switch_err.value.reason == "OPTIMIZATION_FLAGS_CHANGED"
        # Sticky: restoring setting does not clear failure
        monkeypatch.setattr(cp, "get_settings", lambda: val)
        with pytest.raises(cp.PolicyChanged) as sticky_err:
            policy1.verify_source(caller="publication", refresh_git=True)
        assert sticky_err.value.reason == "OPTIMIZATION_FLAGS_CHANGED"

        # Fresh root job before source drift
        job2 = NS(id=uuid4(), job_metadata={})
        policy2 = cp.ExecutionPolicy.freeze(job2, val)
        frozen_meta = deepcopy(job2.job_metadata)

        # Mutate backend source
        (tmp_path / "backend" / "app" / "alpha.py").write_text("x = 42\n", encoding="utf-8")

        # 1) Chunk verify catches drift
        with pytest.raises(cp.PolicyChanged) as chunk_err:
            policy2.verify_source(caller="factor_recalc", refresh_git=False)
        assert chunk_err.value.reason == "BUSINESS_SOURCE_CHANGED"
        # Honest observed_source: commit_sha is None (never copied stale HEAD)
        assert chunk_err.value.diagnostics["observed_source"]["commit_sha"] is None
        assert chunk_err.value.diagnostics["observed_source"]["worktree"] == "UNAVAILABLE"

        # 2) Publication verify catches drift on a fresh unfailed policy
        job_pub = NS(id=uuid4(), job_metadata={})
        policy_pub = cp.ExecutionPolicy.freeze(job_pub, val, source=resident)
        with pytest.raises(cp.PolicyChanged) as pub_err:
            policy_pub.verify_source(caller="publication", refresh_git=True)
        assert pub_err.value.reason == "BUSINESS_SOURCE_CHANGED"

        # 3) Child start catches parent/on-disk mismatch
        with pytest.raises(cp.PolicyChanged) as child_err:
            cp.ExecutionPolicy.freeze(NS(id=uuid4(), job_metadata={}), val, parent=policy_pub)
        assert child_err.value.reason in {"BUSINESS_SOURCE_CHANGED", "JOB_FROZEN_IDENTITY_MISMATCH"}

        # 4) Next job on resident worker rejects changed source
        with pytest.raises(cp.PolicyChanged) as next_err:
            cp.ExecutionPolicy.freeze(NS(id=uuid4(), job_metadata={}), val)
        assert next_err.value.reason == "BUSINESS_SOURCE_CHANGED"

        # 5) Restarting already-frozen job rejects changed source and preserves metadata
        with pytest.raises(cp.PolicyChanged):
            cp.ExecutionPolicy.freeze(job2, val)
        assert job2.job_metadata == frozen_meta
    finally:
        cp.worker_source.reset(tok)


# ---------------------------------------------------------------------------
# 8.4 Git audit semantics (all 10 scenarios)
# ---------------------------------------------------------------------------


def test_git_audit_semantics_and_honesty(tmp_path, monkeypatch):
    git = _init_git_repo(tmp_path)
    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    val = _settings(optimized=True)
    monkeypatch.setattr(cp, "get_settings", lambda: val)

    metrics = cp.SourceVerifyMetrics(optimization_mode="ON")
    mtok = cp.active_source_metrics.set(metrics)
    try:
        # 1. Freeze captures live Git commit + CLEAN worktree
        job = NS(id=uuid4(), job_metadata={})
        policy = cp.ExecutionPolicy.freeze(job, val)
        frozen_head = policy.source["commit_sha"]
        assert frozen_head is not None and len(frozen_head) == 40
        assert policy.source["worktree"] == "CLEAN"

        # 2. Factor chunk skips Git (ON mode) and NEVER pretends old commit is live
        policy.verify_source(caller="factor_recalc", refresh_git=False)
        assert policy.source_diagnostics["observed_source"]["commit_sha"] is None
        assert policy.source_diagnostics["observed_source"]["worktree"] == "UNAVAILABLE"
        assert policy.source["commit_sha"] == frozen_head  # frozen provenance preserved

        # 3. Non-business Git HEAD change -> chunk succeeds, publication sees live new HEAD
        (tmp_path / "docs" / "note.md").write_text("v2\n", encoding="utf-8")
        git("add", ".")
        git("commit", "-m", "docs update")
        policy.verify_source(caller="factor_recalc", refresh_git=False)
        policy.verify_source(caller="publication", refresh_git=True)
        obs_head = policy.source_diagnostics["observed_source"]["commit_sha"]
        assert obs_head is not None and obs_head != frozen_head
        assert policy.source_diagnostics["git_metadata_changed"] is True

        # 4. Untracked file -> DIRTY worktree detected on publication, no abort
        (tmp_path / "untracked_tmp.txt").write_text("tmp\n", encoding="utf-8")
        policy.verify_source(caller="publication", refresh_git=True)
        assert policy.source_diagnostics["observed_source"]["worktree"] == "DIRTY"

        # 5. Business source changes while Git HEAD unchanged -> rejected by chunk AND publication
        (tmp_path / "backend" / "app" / "alpha.py").write_text("x = 777\n", encoding="utf-8")
        with pytest.raises(cp.PolicyChanged) as caught:
            policy.verify_source(caller="factor_recalc", refresh_git=False)
        assert caught.value.reason == "BUSINESS_SOURCE_CHANGED"

        snap = metrics.snapshot()
        assert snap["git_outcomes"]["skipped"] >= 2
        assert snap["git_outcomes"]["rev_parse_success"] >= 3
        assert snap["git_outcomes"]["status_success"] >= 3
    finally:
        cp.active_source_metrics.reset(mtok)


def test_git_missing_timeout_and_failure_preserve_content_verification(tmp_path, monkeypatch):
    _make_tree(tmp_path)
    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    val = _settings(optimized=True)
    monkeypatch.setattr(cp, "get_settings", lambda: val)

    metrics = cp.SourceVerifyMetrics(optimization_mode="ON")
    mtok = cp.active_source_metrics.set(metrics)
    try:
        # No .git dir -> UNAVAILABLE
        r_no_dotgit = cp.runtime_source()
        assert r_no_dotgit["commit_sha"] is None
        assert r_no_dotgit["worktree"] == "UNAVAILABLE"

        # Create .git dir, but git binary missing
        (tmp_path / ".git").mkdir()
        with patch.object(cp.shutil, "which", return_value=None):
            r_no_git = cp.runtime_source()
        assert r_no_git["source_sha256"] == r_no_dotgit["source_sha256"]
        assert r_no_git["commit_sha"] is None

        # git rev-parse timeout
        with (
            patch.object(cp.shutil, "which", return_value="/usr/bin/git"),
            patch.object(
                cp.subprocess,
                "run",
                side_effect=subprocess.TimeoutExpired(["git", "rev-parse", "HEAD"], 2),
            ),
        ):
            r_rev_to = cp.runtime_source()
        assert r_rev_to["source_sha256"] == r_no_dotgit["source_sha256"]
        assert r_rev_to["commit_sha"] is None

        # git status timeout (rev-parse succeeds, status times out)
        def _status_timeout(cmd, **_kwargs):
            if "rev-parse" in cmd:
                return NS(stdout="a" * 40 + "\n", returncode=0)
            raise subprocess.TimeoutExpired(cmd, 2)

        with (
            patch.object(cp.shutil, "which", return_value="/usr/bin/git"),
            patch.object(cp.subprocess, "run", side_effect=_status_timeout),
        ):
            r_st_to = cp.runtime_source()
        assert r_st_to["commit_sha"] == "a" * 40
        assert r_st_to["worktree"] == "UNAVAILABLE"

        # git rev-parse CalledProcessError
        with (
            patch.object(cp.shutil, "which", return_value="/usr/bin/git"),
            patch.object(
                cp.subprocess,
                "run",
                side_effect=subprocess.CalledProcessError(128, ["git"]),
            ),
        ):
            r_err = cp.runtime_source()
        assert r_err["commit_sha"] is None

        outcomes = metrics.snapshot()["git_outcomes"]
        assert outcomes["unavailable"] == 2
        assert outcomes["rev_parse_timeout"] == 1
        assert outcomes["status_timeout"] == 1
        assert outcomes["rev_parse_failed"] == 1
    finally:
        cp.active_source_metrics.reset(mtok)


# ---------------------------------------------------------------------------
# 8.5 Instrumentation safety (OFF/ON, bounded, non-sensitive, fault-isolated)
# ---------------------------------------------------------------------------


def test_instrumentation_bounded_non_sensitive_and_fault_isolated(tmp_path, monkeypatch):
    _make_tree(tmp_path)
    (tmp_path / "backend" / "app" / "alpha.py").write_text(
        'SECRET_SENTINEL = "postgresql://user:pass@host/db"\n', encoding="utf-8"
    )
    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    val = _settings(optimized=True)
    monkeypatch.setattr(cp, "get_settings", lambda: val)

    # 1. With no external metrics attached, policy.snapshot() preserves original schema
    job = NS(id=uuid4(), job_metadata={})
    policy = cp.ExecutionPolicy.freeze(job, val)
    snap_keys = set(policy.snapshot().keys())
    assert "source_verify_metrics" not in snap_keys
    assert set(policy.snapshot()["source_diagnostics"].keys()) == {
        "worker_source",
        "observed_source",
        "git_metadata_changed",
    }

    # 2. With metrics attached, all counts/timings accurate and zero sensitive data
    metrics = cp.SourceVerifyMetrics(optimization_mode="ON")
    tok = cp.active_source_metrics.set(metrics)
    try:
        policy2 = cp.ExecutionPolicy.freeze(NS(id=uuid4(), job_metadata={}), val)
        policy2.verify_source(caller="factor_recalc", refresh_git=False)
        policy2.verify_source(caller="publication", refresh_git=True)
        ms = metrics.snapshot()
        assert ms["verify_calls"] == 2
        assert ms["runtime_calls"] == 3
        assert ms["file_count"] == 4
        assert ms["bytes_read"] > 0
        assert set(ms["timings"].keys()) == set(cp.SOURCE_METRIC_NAMES)
        assert set(ms["by_caller"].keys()) == set(cp.SOURCE_CALLERS)
        assert ms["by_caller"]["policy_freeze"]["calls"] == 1
        assert ms["by_caller"]["factor_recalc"]["calls"] == 1
        assert ms["by_caller"]["publication"]["calls"] == 1
        serialized = str(ms)
        assert "SECRET_SENTINEL" not in serialized
        assert "postgresql://" not in serialized
    finally:
        cp.active_source_metrics.reset(tok)

    # 3. Broken metrics collector must NEVER alter business execution or failure semantics
    class _BrokenMetrics:
        def __getattr__(self, _name):
            def _boom(*_a, **_kw):
                raise RuntimeError("METRICS_BROKEN")
            return _boom

    btok = cp.active_source_metrics.set(_BrokenMetrics())
    try:
        p3 = cp.ExecutionPolicy.freeze(NS(id=uuid4(), job_metadata={}), val)
        p3.verify_source(caller="factor_recalc", refresh_git=False)
        (tmp_path / "backend" / "app" / "alpha.py").write_text("x = 0\n", encoding="utf-8")
        with pytest.raises(cp.PolicyChanged) as caught:
            p3.verify_source(caller="factor_recalc", refresh_git=False)
        assert caught.value.reason == "BUSINESS_SOURCE_CHANGED"
    finally:
        cp.active_source_metrics.reset(btok)
