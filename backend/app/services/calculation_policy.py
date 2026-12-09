"""Per-root execution switches/source and bounded, parameter-free cost evidence."""

import concurrent.futures
import errno
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import threading
from contextvars import ContextVar
from copy import deepcopy
from enum import StrEnum
from time import monotonic

from sqlalchemy import event

from app.core.config import ROOT_DIR, get_settings

FLAGS = (
    "factor_input_reuse_enabled",
    "raw_preflight_batch_enabled",
    "factor_cpu_optimization_enabled",
)
SOURCE_READ_WORKERS = 8
SOURCE_METRIC_NAMES = (
    "source.verify.total",
    "source.runtime.total",
    "source.policy.guard",
    "source.scan.backend",
    "source.scan.config",
    "source.read",
    "source.hash",
    "source.digest",
    "source.git.detect",
    "source.git.rev_parse",
    "source.git.status",
)
SOURCE_CALLERS = frozenset({
    "worker_startup",
    "policy_freeze",
    "factor_recalc",
    "publication",
    "verify_source",
    "direct",
})
GIT_OUTCOME_KEYS = (
    "rev_parse_success",
    "rev_parse_failed",
    "rev_parse_timeout",
    "status_success",
    "status_failed",
    "status_timeout",
    "unavailable",
    "skipped",
)
active_policy = ContextVar("calculation_execution_policy", default=None)
worker_source = ContextVar("calculation_worker_source", default=None)
active_source_metrics = ContextVar("calculation_source_verify_metrics", default=None)
_include_git_audit = ContextVar("calculation_source_include_git", default=True)
_source_caller = ContextVar("calculation_source_caller", default="direct")
_source_opt_override = ContextVar("calculation_source_opt_override", default=None)


class SourceVerifyMetrics:
    """Bounded, fixed-label, zero-sensitivity source verification metrics."""

    def __init__(self, *, optimization_mode="OFF"):
        self._lock = threading.RLock()
        self.optimization_mode = "ON" if optimization_mode == "ON" else "OFF"
        self.timings = {
            name: dict(calls=0, seconds=0.0, min_seconds=None, max_seconds=None, failures=0)
            for name in SOURCE_METRIC_NAMES
        }
        self.git_outcomes = dict.fromkeys(GIT_OUTCOME_KEYS, 0)
        self.by_caller = {
            name: dict(calls=0, seconds=0.0, failures=0) for name in sorted(SOURCE_CALLERS)
        }
        self.verify_calls = 0
        self.runtime_calls = 0
        self.last_file_count = 0
        self.total_file_count = 0
        self.last_bytes_read = 0
        self.total_bytes_read = 0

    def record_timing(self, name, seconds, *, failed=False):
        if name not in self.timings:
            return
        value = max(0.0, float(seconds))
        with self._lock:
            bucket = self.timings[name]
            bucket["calls"] += 1
            bucket["seconds"] += value
            bucket["failures"] += int(bool(failed))
            if bucket["min_seconds"] is None or value < bucket["min_seconds"]:
                bucket["min_seconds"] = value
            if bucket["max_seconds"] is None or value > bucket["max_seconds"]:
                bucket["max_seconds"] = value

    def record_caller(self, caller, seconds, *, failed=False):
        label = caller if caller in self.by_caller else "direct"
        value = max(0.0, float(seconds))
        with self._lock:
            bucket = self.by_caller[label]
            bucket["calls"] += 1
            bucket["seconds"] += value
            bucket["failures"] += int(bool(failed))

    def record_scan_volume(self, file_count, bytes_read):
        with self._lock:
            self.last_file_count = int(file_count)
            self.total_file_count += int(file_count)
            self.last_bytes_read = int(bytes_read)
            self.total_bytes_read += int(bytes_read)

    def record_git_outcome(self, key):
        if key not in self.git_outcomes:
            return
        with self._lock:
            self.git_outcomes[key] += 1

    def inc_verify(self):
        with self._lock:
            self.verify_calls += 1

    def inc_runtime(self):
        with self._lock:
            self.runtime_calls += 1

    def snapshot(self):
        with self._lock:
            timings = {}
            for name, bucket in self.timings.items():
                calls = bucket["calls"]
                timings[name] = dict(
                    calls=calls,
                    seconds=bucket["seconds"],
                    avg_seconds=(bucket["seconds"] / calls) if calls else 0.0,
                    min_seconds=bucket["min_seconds"],
                    max_seconds=bucket["max_seconds"],
                    failures=bucket["failures"],
                )
            return dict(
                schema="factor03.source-verify-metrics.v1",
                optimization_mode=self.optimization_mode,
                timings_nested=True,
                nesting_note=(
                    "source.verify.total includes source.policy.guard and source.runtime.total; "
                    "source.runtime.total includes scan, read, hash, digest and git sub-stages."
                ),
                verify_calls=self.verify_calls,
                runtime_calls=self.runtime_calls,
                file_count=self.last_file_count,
                file_count_total=self.total_file_count,
                bytes_read=self.last_bytes_read,
                bytes_read_total=self.total_bytes_read,
                timings=timings,
                git_outcomes=dict(self.git_outcomes),
                by_caller=deepcopy(self.by_caller),
            )


def _active_metrics_collectors():
    collectors = []
    ctx = active_source_metrics.get()
    if ctx is not None:
        collectors.append(ctx)
    policy = active_policy.get()
    if policy is not None:
        pm = getattr(policy, "source_verify_metrics", None)
        if pm is not None and pm is not ctx:
            collectors.append(pm)
    return collectors


def _emit_metric(method_name, *args, **kwargs):
    for collector in _active_metrics_collectors():
        try:
            getattr(collector, method_name)(*args, **kwargs)
        except Exception:
            pass  # Metrics must never alter business execution or failure semantics.


def _source_opt_enabled(settings=None):
    override = _source_opt_override.get()
    if override is not None:
        return bool(override)
    target = settings if settings is not None else get_settings()
    value = getattr(target, "source_verify_optimization_enabled", False)
    if type(value) is not bool:
        raise ValueError("CALCULATION_POLICY_INVALID")
    return value


class PolicyChangeReason(StrEnum):
    BUSINESS_SOURCE_CHANGED = "BUSINESS_SOURCE_CHANGED"
    OPTIMIZATION_FLAGS_CHANGED = "OPTIMIZATION_FLAGS_CHANGED"
    JOB_FROZEN_IDENTITY_MISMATCH = "JOB_FROZEN_IDENTITY_MISMATCH"
    SOURCE_UNAVAILABLE = "SOURCE_UNAVAILABLE"


class PolicyChanged(ValueError):
    """Keep the public code stable; diagnostics contain only hashes/enums."""

    def __init__(self, reason, frozen=None, observed=None):
        super().__init__("CALCULATION_POLICY_CHANGED")
        self.reason = PolicyChangeReason(reason).value
        self.diagnostics = dict(
            policy_change_reason=self.reason,
            frozen_source=source_audit(frozen),
            observed_source=source_audit(observed),
        )

    @property
    def display_message(self):
        return f"CALCULATION_POLICY_CHANGED [reason={self.reason}]"


def source_audit(source):
    source = source if isinstance(source, dict) else {}
    digest, commit = source.get("source_sha256"), source.get("commit_sha")
    return dict(
        source_sha256=digest if isinstance(digest, str) and
            re.fullmatch(r"[0-9a-f]{64}", digest) else None,
        commit_sha=commit if isinstance(commit, str) and
            re.fullmatch(r"[0-9a-f]{40}", commit) else None,
        worktree=source.get("worktree") if source.get("worktree") in
            ("CLEAN", "DIRTY", "UNAVAILABLE") else "UNAVAILABLE",
    )


def calculation_source_identity(source):
    if (not isinstance(source, dict)
            or not set(source) <= {"source_sha256", "commit_sha", "worktree"}
            or not isinstance(source.get("source_sha256"), str)
            or re.fullmatch(r"[0-9a-f]{64}", source["source_sha256"]) is None
            or (source.get("commit_sha") is not None and (
                not isinstance(source["commit_sha"], str)
                or re.fullmatch(r"[0-9a-f]{40}", source["commit_sha"]) is None))
            or ("worktree" in source and source["worktree"] not in
                ("CLEAN", "DIRTY", "UNAVAILABLE"))):
        raise ValueError("CALCULATION_SOURCE_UNAVAILABLE")
    return source["source_sha256"]


def _source(source=None, *, include_git=True, caller="direct", optimized=None):
    git_token = _include_git_audit.set(bool(include_git))
    caller_token = _source_caller.set(caller)
    opt_token = _source_opt_override.set(optimized) if optimized is not None else None
    try:
        result = runtime_source() if source is None else deepcopy(source)
        calculation_source_identity(result)
        return result
    except (OSError, ValueError):
        raise PolicyChanged("SOURCE_UNAVAILABLE") from None
    finally:
        if opt_token is not None:
            _source_opt_override.reset(opt_token)
        _source_caller.reset(caller_token)
        _include_git_audit.reset(git_token)


def _scandir_collect(root_str, rel_prefix, suffixes, out_entries):
    with os.scandir(root_str) as entries:
        for entry in entries:
            if entry.is_symlink():
                raise ValueError("CALCULATION_SOURCE_UNTRUSTED")
            name = entry.name
            rel = f"{rel_prefix}/{name}"
            if entry.is_dir(follow_symlinks=False):
                _scandir_collect(entry.path, rel, suffixes, out_entries)
            elif entry.is_file(follow_symlinks=False):
                if os.path.splitext(name)[1] in suffixes:
                    out_entries.append((rel, entry.path))


def _read_regular_file_checked(full_path):
    if hasattr(os, "O_NOFOLLOW"):
        try:
            fd = os.open(full_path, os.O_RDONLY | os.O_NOFOLLOW)
        except OSError as exc:
            if exc.errno == errno.ELOOP:
                raise ValueError("CALCULATION_SOURCE_UNTRUSTED") from None
            raise
        try:
            st_before = os.fstat(fd)
            if not stat.S_ISREG(st_before.st_mode):
                raise ValueError("CALCULATION_SOURCE_UNTRUSTED")
            chunks = []
            while True:
                chunk = os.read(fd, 65536)
                if not chunk:
                    break
                chunks.append(chunk)
            st_after = os.fstat(fd)
            before_id = (
                st_before.st_dev, st_before.st_ino, st_before.st_size, st_before.st_mtime_ns
            )
            after_id = (
                st_after.st_dev, st_after.st_ino, st_after.st_size, st_after.st_mtime_ns
            )
            data = b"".join(chunks)
            if before_id != after_id or len(data) != st_after.st_size:
                raise ValueError("CALCULATION_SOURCE_UNAVAILABLE")
            return data
        finally:
            os.close(fd)
    if os.path.islink(full_path):
        raise ValueError("CALCULATION_SOURCE_UNTRUSTED")
    with open(full_path, "rb") as handle:
        st_before = os.fstat(handle.fileno())
        if not stat.S_ISREG(st_before.st_mode):
            raise ValueError("CALCULATION_SOURCE_UNTRUSTED")
        data = handle.read()
        st_after = os.fstat(handle.fileno())
        before_id = (
            st_before.st_dev, st_before.st_ino, st_before.st_size, st_before.st_mtime_ns
        )
        after_id = (
            st_after.st_dev, st_after.st_ino, st_after.st_size, st_after.st_mtime_ns
        )
        if before_id != after_id or len(data) != st_after.st_size:
            raise ValueError("CALCULATION_SOURCE_UNAVAILABLE")
        return data


def _collect_source_files_legacy():
    files = {}
    read_seconds = 0.0
    hash_seconds = 0.0
    total_bytes = 0
    for directory, suffixes in (("backend", {".py"}), ("config", {".yaml"})):
        scan_metric = f"source.scan.{directory}"
        scan_started = monotonic()
        scan_failed = False
        matched = []
        try:
            base = ROOT_DIR / directory
            if base.is_symlink():
                raise ValueError("CALCULATION_SOURCE_UNTRUSTED")
            if not base.is_dir():
                raise ValueError("CALCULATION_SOURCE_UNAVAILABLE")
            for path in sorted(base.rglob("*")):
                if path.is_symlink():
                    raise ValueError("CALCULATION_SOURCE_UNTRUSTED")
                if path.is_file() and path.suffix in suffixes:
                    matched.append(path)
            if not matched:
                raise ValueError("CALCULATION_SOURCE_UNAVAILABLE")
        except BaseException:
            scan_failed = True
            raise
        finally:
            _emit_metric("record_timing", scan_metric, monotonic() - scan_started,
                         failed=scan_failed)
        for path in matched:
            r0 = monotonic()
            try:
                raw = path.read_bytes()
            except BaseException:
                _emit_metric("record_timing", "source.read", read_seconds + (monotonic() - r0),
                             failed=True)
                raise
            r1 = monotonic()
            read_seconds += r1 - r0
            total_bytes += len(raw)
            files[path.relative_to(ROOT_DIR).as_posix()] = hashlib.sha256(raw).hexdigest()
            hash_seconds += monotonic() - r1
    _emit_metric("record_timing", "source.read", read_seconds, failed=False)
    _emit_metric("record_timing", "source.hash", hash_seconds, failed=False)
    return files, total_bytes


def _collect_source_files_optimized():
    entries = []
    for directory, suffixes in (("backend", {".py"}), ("config", {".yaml"})):
        scan_metric = f"source.scan.{directory}"
        scan_started = monotonic()
        scan_failed = False
        try:
            base = ROOT_DIR / directory
            if base.is_symlink():
                raise ValueError("CALCULATION_SOURCE_UNTRUSTED")
            if not base.is_dir():
                raise ValueError("CALCULATION_SOURCE_UNAVAILABLE")
            before = len(entries)
            _scandir_collect(str(base), directory, suffixes, entries)
            if len(entries) == before:
                raise ValueError("CALCULATION_SOURCE_UNAVAILABLE")
        except BaseException:
            scan_failed = True
            raise
        finally:
            _emit_metric("record_timing", scan_metric, monotonic() - scan_started,
                         failed=scan_failed)
    entries.sort(key=lambda item: item[0])
    read_started = monotonic()
    read_failed = False
    try:
        if len(entries) <= 1:
            payloads = [(rel, _read_regular_file_checked(full)) for rel, full in entries]
        else:
            workers = min(SOURCE_READ_WORKERS, len(entries))
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                payloads = list(
                    pool.map(lambda item: (item[0], _read_regular_file_checked(item[1])), entries)
                )
    except BaseException:
        read_failed = True
        raise
    finally:
        _emit_metric("record_timing", "source.read", monotonic() - read_started, failed=read_failed)
    hash_started = monotonic()
    files = {}
    total_bytes = 0
    for rel, raw in payloads:
        total_bytes += len(raw)
        files[rel] = hashlib.sha256(raw).hexdigest()
    _emit_metric("record_timing", "source.hash", monotonic() - hash_started, failed=False)
    return files, total_bytes


def runtime_source():
    started = monotonic()
    caller = _source_caller.get()
    failed = False
    _emit_metric("inc_runtime")
    try:
        optimized = _source_opt_enabled()
        files, total_bytes = (
            _collect_source_files_optimized() if optimized else _collect_source_files_legacy()
        )
        if not files:
            raise ValueError("CALCULATION_SOURCE_UNAVAILABLE")
        _emit_metric("record_scan_volume", len(files), total_bytes)
        digest_started = monotonic()
        source_sha256 = hashlib.sha256(
            json.dumps(files, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        _emit_metric("record_timing", "source.digest", monotonic() - digest_started, failed=False)
        commit, worktree = None, "UNAVAILABLE"
        if not _include_git_audit.get():
            _emit_metric("record_git_outcome", "skipped")
        else:
            # Runtime images can omit Git. Never infer a commit from an environment value.
            detect_started = monotonic()
            has_git = bool(shutil.which("git")) and (ROOT_DIR / ".git").exists()
            _emit_metric("record_timing", "source.git.detect", monotonic() - detect_started,
                         failed=False)
            if not has_git:
                _emit_metric("record_git_outcome", "unavailable")
            else:
                rev_started = monotonic()
                rev_failed = False
                try:
                    value = subprocess.run(
                        ["git", "rev-parse", "HEAD"],
                        cwd=ROOT_DIR,
                        capture_output=True,
                        text=True,
                        timeout=2,
                        check=True,
                    ).stdout.strip()
                except subprocess.TimeoutExpired:
                    rev_failed = True
                    _emit_metric("record_git_outcome", "rev_parse_timeout")
                    value = None
                except (OSError, subprocess.SubprocessError):
                    rev_failed = True
                    _emit_metric("record_git_outcome", "rev_parse_failed")
                    value = None
                finally:
                    _emit_metric("record_timing", "source.git.rev_parse",
                                 monotonic() - rev_started, failed=rev_failed)
                if isinstance(value, str) and re.fullmatch("[0-9a-f]{40}", value):
                    commit = value
                    _emit_metric("record_git_outcome", "rev_parse_success")
                    status_started = monotonic()
                    status_failed = False
                    try:
                        dirty = subprocess.run(
                            ["git", "status", "--porcelain", "--untracked-files=all"],
                            cwd=ROOT_DIR, capture_output=True, timeout=2, check=True,
                        ).stdout
                        worktree = "DIRTY" if dirty.strip() else "CLEAN"
                        _emit_metric("record_git_outcome", "status_success")
                    except subprocess.TimeoutExpired:
                        status_failed = True
                        _emit_metric("record_git_outcome", "status_timeout")
                    except (OSError, subprocess.SubprocessError):
                        status_failed = True
                        _emit_metric("record_git_outcome", "status_failed")
                    finally:
                        _emit_metric("record_timing", "source.git.status",
                                     monotonic() - status_started, failed=status_failed)
                elif not rev_failed:
                    _emit_metric("record_git_outcome", "rev_parse_failed")
        return dict(
            source_sha256=source_sha256,
            commit_sha=commit,
            worktree=worktree,
        )
    except BaseException:
        failed = True
        raise
    finally:
        elapsed = monotonic() - started
        _emit_metric("record_timing", "source.runtime.total", elapsed, failed=failed)
        _emit_metric("record_caller", caller, elapsed, failed=failed)


def flag_values(settings):
    result = {name: getattr(settings, name) for name in FLAGS}
    if any(type(value) is not bool for value in result.values()):
        raise ValueError("CALCULATION_POLICY_INVALID")
    return result


def request_range(metadata, target=None):
    result = {k: str(metadata[k]) for k in ("start", "end", "mode") if k in (metadata or {})}
    if target is not None:
        result.setdefault("start", str(target))
        result.setdefault("end", str(target))
    return result


class ExecutionPolicy:
    @classmethod
    def freeze(cls, job, settings, *, source=None, parent=None):
        source_opt = _source_opt_enabled(settings)
        observed = _source(source, include_git=True, caller="policy_freeze", optimized=source_opt)
        source = observed
        resident = worker_source.get()
        if (resident is not None
                and calculation_source_identity(observed) !=
                calculation_source_identity(_source(resident))):
            # A resident Worker cannot relabel already imported Python modules
            # with a later on-disk release while accepting the next Job.
            raise PolicyChanged("BUSINESS_SOURCE_CHANGED", resident, observed)
        if resident is not None:
            source = deepcopy(resident)
        flags = flag_values(settings)
        if parent is not None:
            parent.guard(settings)
            if calculation_source_identity(parent.source) != calculation_source_identity(observed):
                raise PolicyChanged("JOB_FROZEN_IDENTITY_MISMATCH", parent.source, observed)
            source = deepcopy(parent.source)
        record = dict(
            schema_version="biz-perf-01.execution.v1",
            job_id=str(job.id),
            root_job_id=parent.record["root_job_id"] if parent else str(job.id),
            flags=flags,
            source=source,
            commit_status="LOCAL_HEAD_WITH_ACTUAL_SOURCE_DIGEST"
                if source.get("commit_sha") else "UNAVAILABLE",
            request=request_range(job.job_metadata, getattr(job, "target_trade_date", None)),
        )
        old = (job.job_metadata or {}).get("calculation_execution")
        if "calculation_execution" in (job.job_metadata or {}):
            try:
                valid = (isinstance(old, dict)
                    and all(old.get(k) == record[k] for k in (
                        "schema_version", "job_id", "root_job_id", "flags", "request"))
                    and isinstance(old.get("flags"), dict)
                    and all(type(v) is bool for v in old["flags"].values())
                    and calculation_source_identity(old.get("source")) ==
                        calculation_source_identity(observed))
            except ValueError:
                valid = False
            if not valid:
                raise PolicyChanged("JOB_FROZEN_IDENTITY_MISMATCH",
                                    old.get("source") if isinstance(old, dict) else None, observed)
            # A revalidation is not permission to rewrite the original evidence.
            record, source = deepcopy(old), deepcopy(old["source"])
        self = cls()
        self._record, self.source, self.closed = record, source, False
        self._source_verify_optimized = source_opt
        self.failure = None
        self.source_diagnostics = dict(
            worker_source=source_audit(resident), observed_source=source_audit(observed),
            git_metadata_changed=source_audit(source) != source_audit(observed),
        )
        self.source_verify_metrics = SourceVerifyMetrics(
            optimization_mode="ON" if source_opt else "OFF"
        )
        self.reads, self.driver_reads, self.sql, self.stages = {}, {}, {}, {}
        self.started = monotonic()
        job.job_metadata = {**dict(job.job_metadata or {}), "calculation_execution": self.record}
        return self

    @property
    def record(self):
        return deepcopy(self._record)

    def guard(self, settings=None):
        if self.closed:
            raise ValueError("CALCULATION_POLICY_CLOSED")
        if self.failure is not None:
            raise self.failure
        target = settings or get_settings()
        try:
            flags = flag_values(target)
            opt_enabled = _source_opt_enabled(target)
        except ValueError:
            self._reject("OPTIMIZATION_FLAGS_CHANGED", self.source)
        if flags != self._record["flags"] or opt_enabled != self._source_verify_optimized:
            self._reject("OPTIMIZATION_FLAGS_CHANGED", self.source)

    def _reject(self, reason, observed):
        error = PolicyChanged(reason, self.source, observed)
        if self.failure is None:
            self.failure = error
        raise error

    def verify_source(self, *, caller="verify_source", refresh_git=True):
        started = monotonic()
        failed = False
        _emit_metric("inc_verify")
        try:
            guard_started = monotonic()
            guard_failed = False
            try:
                self.guard()
            except BaseException:
                guard_failed = True
                raise
            finally:
                _emit_metric("record_timing", "source.policy.guard",
                             monotonic() - guard_started, failed=guard_failed)
            include_git = True if (not self._source_verify_optimized or refresh_git) else False
            try:
                observed = _source(
                    include_git=include_git,
                    caller=caller,
                    optimized=self._source_verify_optimized,
                )
            except PolicyChanged:
                self._reject("SOURCE_UNAVAILABLE", None)
            if calculation_source_identity(observed) != calculation_source_identity(self.source):
                self._reject("BUSINESS_SOURCE_CHANGED", observed)
            self.source_diagnostics.update(
                observed_source=source_audit(observed),
                git_metadata_changed=source_audit(self.source) != source_audit(observed),
            )
        except BaseException:
            failed = True
            raise
        finally:
            _emit_metric("record_timing", "source.verify.total", monotonic() - started,
                         failed=failed)

    def observe_fetch(self, name, rows, seconds):
        if not re.fullmatch(r"[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)?", name):
            raise ValueError("CALCULATION_METRIC_LABEL_INVALID")
        value = self.reads.setdefault(name, dict(rows=0, fetches=0, seconds=0.0))
        value["rows"] += rows
        value["fetches"] += 1
        value["seconds"] += seconds

    def observe_stage(self, name, kind, seconds, failed):
        if name not in self.stages and len(self.stages) >= 64:
            raise ValueError("CALCULATION_METRIC_BUDGET_EXCEEDED")
        value = self.stages.setdefault(name, dict(kind=kind, calls=0, seconds=0.0, failures=0))
        value["calls"] += 1
        value["seconds"] += seconds
        value["failures"] += int(failed)

    def observe_driver_fetch(self, name, rows, seconds, failed=False):
        value = self.driver_reads.setdefault(name, dict(
            rows=0, calls=0, seconds=0.0, failures=0, incomplete_calls=0,
        ))
        value["calls"] += 1
        value["seconds"] += seconds
        value["failures"] += int(failed)
        value["incomplete_calls"] += int(rows is None)
        if rows is not None:
            value["rows"] += rows

    def snapshot(self, job_id=None, metadata=None, target=None):
        result = self.record
        if job_id is not None:
            result["job_id"] = str(job_id)
        if metadata is not None:
            result["request"] = request_range(metadata, target)
        result.update(
            source_diagnostics=deepcopy(self.source_diagnostics),
            **({"policy_change": deepcopy(self.failure.diagnostics)} if self.failure else {}),
            reads=deepcopy(self.reads),
            driver_reads=deepcopy(self.driver_reads),
            sql=deepcopy(self.sql),
            stages=deepcopy(self.stages),
            elapsed_seconds=monotonic() - self.started,
            fetch_scope="DELIVERED_PARTITIONS_NOT_WIRE_FETCH",
            driver_fetch_scope="SERVER_CURSOR_FETCHMANY_INCLUDING_PRIMING_AND_EOF",
            timings_nested=True,
            counter_scope="ROOT_CUMULATIVE_INCLUDING_CHILDREN",
        )
        return result

    def close(self):
        self.closed = True


class DriverFetchObserver:
    """Observe actual psycopg named FETCH calls without changing transport size.

    The factory is restored before the pinned connection can return to a pool.
    Retain counters only, never rows, SQL text, arguments or driver addresses.
    """

    def __init__(self, db, name, policy):
        self.driver = db.connection().connection.driver_connection
        self.previous = self.driver.server_cursor_factory
        base = getattr(self.previous, "_calculation_base_factory", self.previous)

        class TracedCursor(base):
            _calculation_base_factory = base

            def fetchmany(cursor, *args, **kwargs):
                began = monotonic()
                try:
                    rows = super().fetchmany(*args, **kwargs)
                except BaseException:
                    from app.services.performance_diagnostics import driver_fetch

                    driver_fetch(monotonic()-began, None)
                    policy.observe_driver_fetch(name, None, monotonic()-began, failed=True)
                    raise
                from app.services.performance_diagnostics import driver_fetch

                driver_fetch(monotonic()-began, len(rows))
                policy.observe_driver_fetch(name, len(rows), monotonic()-began)
                return rows

        self.driver.server_cursor_factory = TracedCursor

    def close(self):
        self.driver.server_cursor_factory = self.previous


def effective_flag(settings, name):
    if name not in FLAGS:
        raise ValueError("CALCULATION_POLICY_INVALID")
    policy = active_policy.get()
    if policy is None:
        return getattr(settings, name)
    policy.guard(settings)
    return policy.record["flags"][name]


class QueryObserver:
    """Only operation counts/durations; no SQL, arguments, addresses or row contents."""

    def __init__(self, engine, policy):
        self.engine, self.policy = engine, policy
        self.registered = []

    def before(self, conn, cursor, statement, parameters, context, many):
        if active_policy.get() is self.policy:
            op = statement.lstrip().split(None, 1)[0].upper() if statement.strip() else "OTHER"
            op = (
                op
                if op
                in {
                    "SELECT",
                    "INSERT",
                    "UPDATE",
                    "DELETE",
                    "WITH",
                    "LOCK",
                    "SET",
                    "CREATE",
                    "DROP",
                    "SAVEPOINT",
                    "RELEASE",
                    "ROLLBACK",
                }
                else "OTHER"
            )
            context.calculation_policy_query = (op, monotonic())
            self.policy.sql.setdefault(op, dict(count=0, seconds=0.0, failures=0))["count"] += 1

    def after(self, conn, cursor, statement, parameters, context, many):
        value = getattr(context, "calculation_policy_query", None)
        if value is not None:
            self.policy.sql[value[0]]["seconds"] += monotonic() - value[1]
            context.calculation_policy_query = None

    def failed(self, error):
        context = error.execution_context
        value = getattr(context, "calculation_policy_query", None)
        if value is not None:
            self.policy.sql[value[0]]["failures"] += 1
            self.policy.sql[value[0]]["seconds"] += monotonic() - value[1]
            context.calculation_policy_query = None

    def install(self):
        for name, handler in (
            ("before_cursor_execute", self.before),
            ("after_cursor_execute", self.after),
            ("handle_error", self.failed),
        ):
            event.listen(self.engine, name, handler)
            self.registered.append((name, handler))

    def close(self):
        for name, handler in reversed(self.registered):
            event.remove(self.engine, name, handler)
        self.registered.clear()
