"""FACTOR-04 carryover regressions:
B1: Source verification concurrent safety boundaries (all 7 deterministic scenarios).
B2: ExecutionPolicy optimization switch persistence & v1/v2 backward compatibility.
"""

import os
import shutil
import stat
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace as NS
from uuid import uuid4

import pytest
from app.services import calculation_policy as cp


def _settings(*, source_opt=False, cpu_opt=False):
    return NS(
        factor_input_reuse_enabled=False,
        raw_preflight_batch_enabled=False,
        factor_cpu_optimization_enabled=cpu_opt,
        source_verify_optimization_enabled=source_opt,
    )


def _legacy_v1_settings():
    """Simulates legacy settings namespace without source_verify_optimization_enabled."""
    return NS(
        factor_input_reuse_enabled=False,
        raw_preflight_batch_enabled=False,
        factor_cpu_optimization_enabled=False,
    )


def _make_tree(root: Path):
    (root / "backend" / "app" / "sub").mkdir(parents=True, exist_ok=True)
    (root / "config").mkdir(parents=True, exist_ok=True)
    (root / "backend" / "app" / "alpha.py").write_text("x = 1\n", encoding="utf-8")
    (root / "backend" / "app" / "sub" / "beta.py").write_text("y = 2\n", encoding="utf-8")
    (root / "config" / "strategy.yaml").write_text("k: 1\n", encoding="utf-8")


def _src(digest="a" * 64):
    return dict(source_sha256=digest, commit_sha="1" * 40, worktree="CLEAN")


# ===========================================================================
# B1: Source verification concurrent safety boundary (7 deterministic cases)
# ===========================================================================


def test_b1_01_normal_source_file_read_matches_legacy(tmp_path, monkeypatch):
    _make_tree(tmp_path)
    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(cp, "get_settings", lambda: _settings(source_opt=False))
    legacy = cp.runtime_source()
    monkeypatch.setattr(cp, "get_settings", lambda: _settings(source_opt=True))
    optimized = cp.runtime_source()
    assert optimized["source_sha256"] == legacy["source_sha256"]


def test_b1_02_final_file_replaced_with_symlink_between_scan_and_read(tmp_path, monkeypatch):
    _make_tree(tmp_path)
    outside = tmp_path / "outside.py"
    outside.write_text("evil = True\n", encoding="utf-8")
    target = tmp_path / "backend" / "app" / "sub" / "beta.py"
    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(cp, "get_settings", lambda: _settings(source_opt=True))

    real_read = cp._read_regular_file_checked
    real_lstat = os.lstat
    swapped = False
    simulated_link = False

    def swap_before_read(full_path, *args, **kwargs):
        nonlocal swapped, simulated_link
        if not swapped and Path(full_path) == target:
            swapped = True
            try:
                target.unlink()
                target.symlink_to(outside)
            except (OSError, NotImplementedError):
                # Windows non-admin lacks symlink privilege: restore file and inject
                # deterministic S_IFLNK lstat on target path (real symlinks used on Linux CI).
                target.write_text("y = 2\n", encoding="utf-8")
                simulated_link = True
        return real_read(full_path, *args, **kwargs)

    def lstat_wrapper(path, *args, **kwargs):
        st = real_lstat(path, *args, **kwargs)
        if simulated_link and isinstance(path, (str, os.PathLike)) and Path(path) == target:
            return NS(
                st_mode=stat.S_IFLNK | 0o777,
                st_dev=st.st_dev,
                st_ino=st.st_ino,
                st_size=st.st_size,
                st_mtime_ns=st.st_mtime_ns,
                st_ctime_ns=getattr(st, "st_ctime_ns", st.st_mtime_ns),
            )
        return st

    monkeypatch.setattr(cp, "_read_regular_file_checked", swap_before_read)
    monkeypatch.setattr(cp.os, "lstat", lstat_wrapper)
    with pytest.raises(cp.PolicyChanged) as caught:
        cp._source(include_git=False, optimized=True)
    assert caught.value.reason == "SOURCE_UNAVAILABLE"


def test_b1_03_parent_directory_replaced_with_symlink_after_scan(tmp_path, monkeypatch):
    _make_tree(tmp_path)
    outside_dir = tmp_path / "outside_dir"
    outside_dir.mkdir()
    (outside_dir / "beta.py").write_text("y = 2\n", encoding="utf-8")
    sub_dir = tmp_path / "backend" / "app" / "sub"
    moved_dir = tmp_path / "moved_sub"

    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(cp, "get_settings", lambda: _settings(source_opt=True))

    real_read = cp._read_regular_file_checked
    real_lstat = os.lstat
    swapped = False
    simulated_dir_link = False

    def swap_parent_to_symlink(*args, **kwargs):
        nonlocal swapped, simulated_dir_link
        if not swapped:
            swapped = True
            shutil.move(str(sub_dir), str(moved_dir))
            try:
                sub_dir.symlink_to(outside_dir, target_is_directory=True)
            except (OSError, NotImplementedError):
                shutil.move(str(moved_dir), str(sub_dir))
                simulated_dir_link = True
        return real_read(*args, **kwargs)

    def lstat_wrapper(path, *args, **kwargs):
        st = real_lstat(path, *args, **kwargs)
        if simulated_dir_link and isinstance(path, (str, os.PathLike)) and Path(path) == sub_dir:
            return NS(
                st_mode=stat.S_IFLNK | 0o777,
                st_dev=st.st_dev,
                st_ino=st.st_ino,
                st_size=st.st_size,
                st_mtime_ns=st.st_mtime_ns,
                st_ctime_ns=getattr(st, "st_ctime_ns", st.st_mtime_ns),
            )
        return st

    monkeypatch.setattr(cp, "_read_regular_file_checked", swap_parent_to_symlink)
    monkeypatch.setattr(cp.os, "lstat", lstat_wrapper)
    with pytest.raises(cp.PolicyChanged) as caught:
        cp._source(include_git=False, optimized=True)
    assert caught.value.reason == "SOURCE_UNAVAILABLE"


def test_b1_04_directory_renamed_or_replaced_after_scan(tmp_path, monkeypatch):
    _make_tree(tmp_path)
    replacement_dir = tmp_path / "replacement_sub"
    replacement_dir.mkdir()
    (replacement_dir / "beta.py").write_text("y = 2\n", encoding="utf-8")
    sub_dir = tmp_path / "backend" / "app" / "sub"
    moved_dir = tmp_path / "moved_sub_plain"

    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(cp, "get_settings", lambda: _settings(source_opt=True))

    real_read = cp._read_regular_file_checked
    swapped = False

    def replace_directory(*args, **kwargs):
        nonlocal swapped
        if not swapped:
            swapped = True
            shutil.move(str(sub_dir), str(moved_dir))
            shutil.move(str(replacement_dir), str(sub_dir))
        return real_read(*args, **kwargs)

    monkeypatch.setattr(cp, "_read_regular_file_checked", replace_directory)
    with pytest.raises(cp.PolicyChanged) as caught:
        cp._source(include_git=False, optimized=True)
    assert caught.value.reason == "SOURCE_UNAVAILABLE"


@pytest.mark.parametrize("mutation", ["added", "deleted"])
def test_b1_05_file_added_or_deleted_between_scan_and_read(tmp_path, monkeypatch, mutation):
    _make_tree(tmp_path)
    sub_dir = tmp_path / "backend" / "app" / "sub"
    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(cp, "get_settings", lambda: _settings(source_opt=True))

    real_read = cp._read_regular_file_checked
    mutated = False

    def mutate_before_read(*args, **kwargs):
        nonlocal mutated
        if not mutated:
            mutated = True
            if mutation == "added":
                (sub_dir / "injected.py").write_text("z = 3\n", encoding="utf-8")
            else:
                (sub_dir / "beta.py").unlink()
        return real_read(*args, **kwargs)

    monkeypatch.setattr(cp, "_read_regular_file_checked", mutate_before_read)
    with pytest.raises(cp.PolicyChanged) as caught:
        cp._source(include_git=False, optimized=True)
    assert caught.value.reason == "SOURCE_UNAVAILABLE"


def test_b1_06_file_content_modified_during_read(tmp_path, monkeypatch):
    _make_tree(tmp_path)
    target = tmp_path / "backend" / "app" / "alpha.py"
    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(cp, "get_settings", lambda: _settings(source_opt=True))

    real_fstat = os.fstat
    calls = 0

    def mutated_fstat(fd):
        nonlocal calls
        st = real_fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            return st
        calls += 1
        if calls % 2 == 0:
            # Deterministically simulate content & mtime change during read.
            return NS(
                st_mode=st.st_mode,
                st_dev=st.st_dev,
                st_ino=st.st_ino,
                st_size=st.st_size,
                st_mtime_ns=st.st_mtime_ns + 1_000_000,
                st_ctime_ns=getattr(st, "st_ctime_ns", st.st_mtime_ns) + 1_000_000,
            )
        return st

    monkeypatch.setattr(cp.os, "fstat", mutated_fstat)
    assert target.exists()
    with pytest.raises(cp.PolicyChanged) as caught:
        cp._source(include_git=False, optimized=True)
    assert caught.value.reason == "SOURCE_UNAVAILABLE"


def test_b1_07_concurrent_file_size_and_identity_change_during_read(tmp_path, monkeypatch):
    _make_tree(tmp_path)
    target = tmp_path / "backend" / "app" / "sub" / "beta.py"
    target_stat = target.lstat()
    replacement = tmp_path / "beta_new.py"
    replacement.write_text("y = 9999999\n", encoding="utf-8")
    monkeypatch.setattr(cp, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(cp, "get_settings", lambda: _settings(source_opt=True))

    real_fstat = os.fstat
    replaced = False

    def atomic_replace_mid_read(fd):
        nonlocal replaced
        st = real_fstat(fd)
        if not replaced and (st.st_dev, st.st_ino) == (target_stat.st_dev, target_stat.st_ino):
            replaced = True
            # Replace target atomically on disk while target's own fd is open.
            # On Windows an open handle blocks os.replace, so simulate fstat size+inode drift.
            try:
                os.replace(replacement, target)
            except PermissionError:
                return NS(
                    st_mode=st.st_mode,
                    st_dev=st.st_dev,
                    st_ino=st.st_ino + 1,
                    st_size=st.st_size + 5,
                    st_mtime_ns=st.st_mtime_ns,
                    st_ctime_ns=getattr(st, "st_ctime_ns", st.st_mtime_ns),
                )
        return st

    monkeypatch.setattr(cp.os, "fstat", atomic_replace_mid_read)
    with pytest.raises(cp.PolicyChanged) as caught:
        cp._source(include_git=False, optimized=True)
    assert caught.value.reason == "SOURCE_UNAVAILABLE"


# ===========================================================================
# B2: ExecutionPolicy optimization switch persistence & v1/v2 compatibility
# ===========================================================================


@pytest.mark.parametrize("source_opt", [False, True])
def test_b2_01_new_job_persists_source_verify_flag_in_v2_record(source_opt):
    s = _settings(source_opt=source_opt)
    job = NS(id=uuid4(), job_metadata={})
    policy = cp.ExecutionPolicy.freeze(job, s, source=_src())

    rec = job.job_metadata["calculation_execution"]
    assert rec["schema_version"] == "biz-perf-01.execution.v5"
    assert rec["source_verify_optimization_enabled"] is source_opt
    assert rec["publication_candidate_lookup_optimization_enabled"] is False
    assert rec["publication_candidate_analyze_enabled"] is False
    assert rec["flags"] == dict.fromkeys(cp.FLAGS, False)
    assert policy.record == rec


def test_b2_02_mid_run_switch_change_detected_and_sticky():
    s = _settings(source_opt=False)
    job = NS(id=uuid4(), job_metadata={})
    policy = cp.ExecutionPolicy.freeze(job, s, source=_src())
    s.source_verify_optimization_enabled = True
    with pytest.raises(cp.PolicyChanged) as caught:
        policy.guard(s)
    assert caught.value.reason == "OPTIMIZATION_FLAGS_CHANGED"
    # Sticky failure even if reverted.
    s.source_verify_optimization_enabled = False
    with pytest.raises(cp.PolicyChanged) as sticky:
        policy.guard(s)
    assert sticky.value.reason == "OPTIMIZATION_FLAGS_CHANGED"


@pytest.mark.parametrize("source_opt", [False, True])
def test_b2_03_worker_restart_recognizes_persisted_switch_when_matching(source_opt):
    s = _settings(source_opt=source_opt)
    job = NS(id=uuid4(), job_metadata={})
    first = cp.ExecutionPolicy.freeze(job, s, source=_src())
    frozen = deepcopy(job.job_metadata["calculation_execution"])

    resumed = cp.ExecutionPolicy.freeze(job, _settings(source_opt=source_opt), source=_src())
    assert resumed.record == frozen
    assert resumed._source_verify_optimized is source_opt
    assert first.record == resumed.record


def test_b2_04_off_v2_job_cannot_be_resumed_under_on_settings():
    job = NS(id=uuid4(), job_metadata={})
    cp.ExecutionPolicy.freeze(job, _settings(source_opt=False), source=_src())
    before = deepcopy(job.job_metadata)

    with pytest.raises(cp.PolicyChanged) as caught:
        cp.ExecutionPolicy.freeze(job, _settings(source_opt=True), source=_src())
    assert caught.value.reason == "JOB_FROZEN_IDENTITY_MISMATCH"
    assert job.job_metadata == before


def test_b2_05_on_v2_job_cannot_be_resumed_under_off_settings():
    job = NS(id=uuid4(), job_metadata={})
    cp.ExecutionPolicy.freeze(job, _settings(source_opt=True), source=_src())
    before = deepcopy(job.job_metadata)

    with pytest.raises(cp.PolicyChanged) as caught:
        cp.ExecutionPolicy.freeze(job, _settings(source_opt=False), source=_src())
    assert caught.value.reason == "JOB_FROZEN_IDENTITY_MISMATCH"
    assert job.job_metadata == before


def test_b2_06_historical_v1_compatibility_distinguished_and_never_silently_defaulted():
    job_id = uuid4()
    v1_record = dict(
        schema_version="biz-perf-01.execution.v1",
        job_id=str(job_id),
        root_job_id=str(job_id),
        flags=dict.fromkeys(cp.FLAGS, False),
        source=_src(),
        commit_status="LOCAL_HEAD_WITH_ACTUAL_SOURCE_DIGEST",
        request={},
    )

    # 1. Historical v1 job CANNOT be resumed with source_verify_optimization_enabled=True.
    job_on = NS(id=job_id, job_metadata={"calculation_execution": deepcopy(v1_record)})
    before_on = deepcopy(job_on.job_metadata)
    with pytest.raises(cp.PolicyChanged) as caught_on:
        cp.ExecutionPolicy.freeze(job_on, _settings(source_opt=True), source=_src())
    assert caught_on.value.reason == "JOB_FROZEN_IDENTITY_MISMATCH"
    assert job_on.job_metadata == before_on

    # 2. Historical v1 job CAN be resumed with OFF settings and keeps v1 metadata verbatim
    #    (never silently upgraded to v2 or mutated with a fake default key).
    job_off = NS(id=job_id, job_metadata={"calculation_execution": deepcopy(v1_record)})
    resumed = cp.ExecutionPolicy.freeze(job_off, _settings(source_opt=False), source=_src())
    assert resumed.record == v1_record
    assert resumed.record["schema_version"] == "biz-perf-01.execution.v1"
    assert "source_verify_optimization_enabled" not in resumed.record
    assert job_off.job_metadata["calculation_execution"] == v1_record

    # 3. v2 record missing source_verify_optimization_enabled MUST be rejected (no False default).
    broken_v2 = {**deepcopy(v1_record), "schema_version": "biz-perf-01.execution.v2"}
    job_v2_missing = NS(id=job_id, job_metadata={"calculation_execution": deepcopy(broken_v2)})
    with pytest.raises(cp.PolicyChanged) as caught_missing:
        cp.ExecutionPolicy.freeze(job_v2_missing, _settings(source_opt=False), source=_src())
    assert caught_missing.value.reason == "JOB_FROZEN_IDENTITY_MISMATCH"
    assert job_v2_missing.job_metadata["calculation_execution"] == broken_v2

    # 4. v2 record with non-bool source_verify_optimization_enabled MUST be rejected.
    bad_type_v2 = {**broken_v2, "source_verify_optimization_enabled": 0}
    job_v2_bad = NS(id=job_id, job_metadata={"calculation_execution": deepcopy(bad_type_v2)})
    with pytest.raises(cp.PolicyChanged) as caught_bad:
        cp.ExecutionPolicy.freeze(job_v2_bad, _settings(source_opt=False), source=_src())
    assert caught_bad.value.reason == "JOB_FROZEN_IDENTITY_MISMATCH"

    # 5. Historical v1 record carrying source_verify_optimization_enabled MUST be rejected.
    tainted_v1 = {**deepcopy(v1_record), "source_verify_optimization_enabled": False}
    job_v1_tainted = NS(id=job_id, job_metadata={"calculation_execution": deepcopy(tainted_v1)})
    with pytest.raises(cp.PolicyChanged) as caught_tainted:
        cp.ExecutionPolicy.freeze(job_v1_tainted, _settings(source_opt=False), source=_src())
    assert caught_tainted.value.reason == "JOB_FROZEN_IDENTITY_MISMATCH"

    # 6. Legacy settings namespace without attribute still freezes cleanly as v3 False.
    new_job = NS(id=uuid4(), job_metadata={})
    cp.ExecutionPolicy.freeze(new_job, _legacy_v1_settings(), source=_src())
    new_exec = new_job.job_metadata["calculation_execution"]
    assert new_exec["schema_version"] == "biz-perf-01.execution.v5"
    assert new_exec["source_verify_optimization_enabled"] is False
    assert new_exec["publication_candidate_lookup_optimization_enabled"] is False
    assert new_exec["publication_candidate_analyze_enabled"] is False
