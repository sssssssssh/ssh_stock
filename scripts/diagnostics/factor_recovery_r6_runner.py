"""Explicit R6 Docker entry point. Importing this module cannot connect or load settings."""

import argparse
import ast
import hashlib
import heapq
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import ExitStack, contextmanager
from functools import wraps
from itertools import zip_longest
from pathlib import Path
from threading import RLock
from time import perf_counter, process_time
from unittest.mock import patch
from uuid import UUID, uuid4

from scripts.diagnostics.factor_recovery_r6_contract import (
    HEAD,
    INDICES,
    MARKER,
    MEMORY,
    SCENARIOS,
    SYSTEM_ID,
    TABLES,
    canonical,
    config,
    digest,
    fixture_identity,
    require,
    rows,
    schedule,
    validate_admission,
    validate_exit,
    validate_metrics,
)
from scripts.diagnostics.factor_recovery_r6_contract import (
    compare_outputs as compare_inline_outputs,
)

PUBLICATION = "backend/app/services/data_publication.py"
GENERATED = {"id", "signal_id", "calc_run_id", "job_id", "calculated_at", "checked_at",
             "created_at", "updated_at"}
OWNER_ROLE = "ssh_stock_test"
ACTIVE_DIAGNOSTICS = None
BUSINESS_STAGES = ("trade_status", "factor", "market", "sector", "theme",
                   "trend_states", "opportunity", "cross_table_quality")
PHASES = {"bootstrap", "owned_database", "migration", "fixture", "seed", "recovery",
          "workload", "worker_job", "factor", "candidate_store", "publication",
          "result_verification", "cleanup", "publication_observer", "candidate_snapshot",
          "publication_gate", "original_finish"}
PHASES.update(BUSINESS_STAGES)
EVENT_LIMIT = 1024
EVENT_BYTES = 1024
BACKEND = Path("/workspace/backend")
STAGE = "container_preflight"
CHILD_DIAGNOSTIC = None
SAFE_EXCEPTIONS = {"ValueError", "RuntimeError", "ModuleNotFoundError", "ImportError",
                   "FileNotFoundError", "PermissionError", "OSError", "LifecycleError",
                   "KeyError", "TypeError", "AttributeError", "TimeoutError"}
STAGES = {"container_preflight", "admission", "git_baseline", "pg_identity",
          "app_import_settings", "child_workload", "result_verification", "cleanup"}

# v1 keeps complete canonical rows in exclusive, durable JSONL sidecars. Legacy inline
# artifacts remain readable for offline historical review, never for a new parent run.
SNAPSHOT_FORMAT = "r6.canonical-rows.v1"
SNAPSHOT_RUN_BYTES = 1024 * 1024
SNAPSHOT_RUN_ROWS = 500
SNAPSHOT_FAN_IN = 8
SNAPSHOT_FETCH_ROWS = 128
SNAPSHOT_METADATA_BYTES = 4 * 1024 * 1024
SNAPSHOT_DISK_FLOOR = 8 * 1024**3
ACTIVE_SNAPSHOTS = None
SNAPSHOT_ROOT = None
PUBLIC_SNAPSHOT_TABLES = {"stock_trade_status_daily", "stock_factor_daily", "market_daily",
                          "sector_factor_daily", "theme_factor_daily", "stock_state_daily",
                          "stock_opportunity_daily", "strategy_signal", "signal_forward_eval",
                          "data_quality_daily"}


def metadata_bytes(path):
    require(not path.is_symlink(), "R6_METADATA_LINK")
    with path.open("rb") as stream:
        raw = stream.read(SNAPSHOT_METADATA_BYTES + 1)
    require(len(raw) <= SNAPSHOT_METADATA_BYTES, "R6_METADATA_SIZE")
    return raw


def read_metadata(path):
    return parse_metadata(metadata_bytes(path))


def parse_metadata(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "R6_METADATA_DUPLICATE_KEY")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)


def snapshot_ref(value):
    return type(value) is dict and "format" in value and (
        "artifact" in value or str(value["format"]).startswith("r6.canonical-rows"))


def snapshot_header(value, root=None):
    root = root if root is not None else SNAPSHOT_ROOT
    require(type(value) is dict and set(value) == {
        "format", "artifact", "owner", "identity", "kind", "table", "rows", "bytes",
        "sha256"} and value["format"] == SNAPSHOT_FORMAT, "R6_SNAPSHOT_SCHEMA")
    require(isinstance(root, Path) and root.is_dir() and not root.is_symlink()
            and root.absolute() == root.resolve(), "R6_SNAPSHOT_BOUNDARY")
    require(type(value["owner"]) is str and re.fullmatch(r"[A-Za-z0-9_-]+\.json", value["owner"])
            and type(value["identity"]) is str
            and re.fullmatch(r"[0-9a-f]{64}", value["identity"])
            and value["kind"] in {"candidate", "published"}
            and type(value["table"]) is str
            and re.fullmatch(r"[a-z_]+", value["table"])
            and type(value["artifact"]) is str
            and re.fullmatch(re.escape(value["owner"])+r"\.snapshot-[0-9a-f]{32}\.jsonl",
                             value["artifact"]), "R6_SNAPSHOT_IDENTITY")
    require(all(type(value[k]) is int and 0 <= value[k] < 2**63 for k in ("rows", "bytes"))
            and type(value["sha256"]) is str
            and re.fullmatch(r"[0-9a-f]{64}", value["sha256"]), "R6_SNAPSHOT_SCHEMA")
    path = root / value["artifact"]
    require(not path.is_symlink() and path.is_file() and path.stat().st_nlink == 1
            and path.stat().st_size == value["bytes"], "R6_SNAPSHOT_FILE")
    return path


def snapshot_rows(value, root=None):
    """Validate while streaming; only exhaustion admits a complete snapshot."""
    path = snapshot_header(value, root)
    count, size, previous = 0, 0, None
    sha = hashlib.sha256(b"[")
    with path.open("rb") as stream:
        header = stream.readline(SNAPSHOT_RUN_BYTES + 1)
        require(header == canonical({key: value[key] for key in (
            "format", "owner", "identity", "kind", "table")}) + b"\n",
            "R6_SNAPSHOT_BINDING")
        size += len(header)
        while True:
            line = stream.readline(SNAPSHOT_RUN_BYTES + 1)
            if not line:
                break
            require(len(line) <= SNAPSHOT_RUN_BYTES and line.endswith(b"\n"),
                    "R6_SNAPSHOT_ROW_SIZE")
            raw = line[:-1]
            row = json.loads(raw)
            require(type(row) is dict and canonical(row) == raw
                    and (previous is None or previous <= raw), "R6_SNAPSHOT_ORDER_OR_ENCODING")
            sha.update(b"," if count else b"")
            sha.update(raw)
            count += 1
            size += len(line)
            previous = raw
            yield raw
    sha.update(b"]")
    require((count, size, sha.hexdigest()) == (value["rows"], value["bytes"], value["sha256"]),
            "R6_SNAPSHOT_INTEGRITY")


def logical_chunks(value):
    """Canonical bytes of the former inline value, including all duplicate rows."""
    if snapshot_ref(value):
        yield b"["
        for index, raw in enumerate(snapshot_rows(value)):
            if index:
                yield b","
            yield raw
        yield b"]"
    elif type(value) is dict:
        yield b"{"
        for index, key in enumerate(sorted(value)):
            if index:
                yield b","
            yield canonical(key)
            yield b":"
            yield from logical_chunks(value[key])
        yield b"}"
    elif type(value) is list:
        yield b"["
        for index, item in enumerate(value):
            if index:
                yield b","
            yield from logical_chunks(item)
        yield b"]"
    else:
        yield canonical(value)


def output_digest(value):
    sha = hashlib.sha256()
    for chunk in logical_chunks(value):
        sha.update(chunk)
    return sha.hexdigest()


def compare_outputs(left, right):
    if snapshot_ref(left) or snapshot_ref(right):
        # Integrity hashes alone are never an equality oracle. Exhaust both streams.
        def values(value):
            if snapshot_ref(value):
                yield from snapshot_rows(value)
            else:
                require(type(value) is list, "R6_OUTPUT_DIVERGENCE")
                yield from (canonical(row) for row in value)
        missing = object()
        with ExitStack() as stack:
            streams = [values(left), values(right)]
            for stream in streams:
                stack.callback(stream.close)
            for a, b in zip_longest(*streams, fillvalue=missing):
                require(a == b, "R6_OUTPUT_DIVERGENCE")
    elif type(left) is dict and type(right) is dict:
        require(left.keys() == right.keys(), "R6_OUTPUT_DIVERGENCE")
        for key in left:
            compare_outputs(left[key], right[key])
    elif type(left) is list and type(right) is list:
        require(len(left) == len(right), "R6_OUTPUT_DIVERGENCE")
        for a, b in zip(left, right, strict=True):
            compare_outputs(a, b)
    else:
        compare_inline_outputs(left, right)


def sync_directory(path):
    if os.name == "posix":
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


class SnapshotStore:
    """Scratch lives only in its own evidence subdirectory; durable rows are never deleted.

    Memory: bounded fetch partition + one bounded run + fixed fan-in. A single
    canonical row exceeding the diagnostic run bound fails closed, never truncates.
    Run enumeration uses integer ranges, not an accumulating list of paths.
    """

    def __init__(self, root, owner, identity):
        self.root, self.owner, self.identity = root, owner, identity
        self.artifacts = []
        require(root.is_dir() and not root.is_symlink() and root.absolute() == root.resolve()
                and not root.is_relative_to(Path.cwd().resolve()), "R6_SNAPSHOT_BOUNDARY")
        require(re.fullmatch(r"[A-Za-z0-9_-]+\.json", owner)
                and re.fullmatch(r"[0-9a-f]{64}", identity), "R6_SNAPSHOT_IDENTITY")

    def disk_check(self, required=0):
        require(shutil.disk_usage(self.root).free >= SNAPSHOT_DISK_FLOOR + required,
                "R6_SNAPSHOT_DISK")

    def create(self, source, kind, table):
        require(kind in {"candidate", "published"} and re.fullmatch(r"[a-z_]+", table),
                "R6_SNAPSHOT_SCHEMA")
        require(len(self.artifacts) < EVENT_LIMIT, "R6_SNAPSHOT_ARTIFACT_LIMIT")
        self.disk_check()
        with tempfile.TemporaryDirectory(prefix=".r6-sort-", dir=self.root) as directory:
            scratch = Path(directory)

            def path(generation, index):
                return scratch / f"{generation}-{index}"

            def write_run(target, values, required):
                self.disk_check(required)
                with target.open("xb") as stream:
                    for raw in values:
                        stream.write(raw + b"\n")

            def merge(generation, start, stop):
                with ExitStack() as stack:
                    streams = [stack.enter_context(path(generation, i).open("rb"))
                               for i in range(start, stop)]
                    for line in heapq.merge(*streams):
                        yield line[:-1]

            count, run_count, size, total_bytes, chunk = 0, 0, 0, 0, []
            for row in source:
                raw = canonical(row)
                require(type(row) is dict and len(raw) + 1 <= SNAPSHOT_RUN_BYTES,
                        "R6_SNAPSHOT_ROW_SIZE")
                if chunk and (size + len(raw) + 1 > SNAPSHOT_RUN_BYTES
                              or len(chunk) == SNAPSHOT_RUN_ROWS):
                    write_run(path(0, run_count), sorted(chunk), size)
                    run_count += 1
                    size, chunk = 0, []
                chunk.append(raw)
                size += len(raw) + 1
                total_bytes += len(raw) + 1
                count += 1
            if chunk:
                write_run(path(0, run_count), sorted(chunk), size)
                run_count += 1
            del chunk
            generation = 0
            while run_count > SNAPSHOT_FAN_IN:
                next_count = 0
                for start in range(0, run_count, SNAPSHOT_FAN_IN):
                    stop = min(start + SNAPSHOT_FAN_IN, run_count)
                    if stop - start == 1:
                        # This run is already sorted. Move only our newly created scratch
                        # file; copying through merge would reproduce the identical bytes.
                        path(generation, start).rename(path(generation + 1, next_count))
                        next_count += 1
                        continue
                    required = sum(path(generation, i).stat().st_size for i in range(start, stop))
                    write_run(path(generation + 1, next_count), merge(generation, start, stop),
                              required)
                    next_count += 1
                    for index in range(start, stop):
                        path(generation, index).unlink()
                generation, run_count = generation + 1, next_count
            sha = hashlib.sha256(b"[")
            header = canonical(dict(format=SNAPSHOT_FORMAT, owner=self.owner,
                                    identity=self.identity, kind=kind, table=table)) + b"\n"
            size = len(header)
            pending = scratch / "complete"
            self.disk_check(total_bytes + len(header))
            with pending.open("xb") as stream:
                stream.write(header)
                for index, raw in enumerate(merge(generation, 0, run_count)):
                    sha.update(b"," if index else b"")
                    sha.update(raw)
                    stream.write(raw + b"\n")
                    size += len(raw) + 1
                stream.flush()
                os.fsync(stream.fileno())
            sha.update(b"]")
            name = self.owner + ".snapshot-" + uuid4().hex + ".jsonl"
            # Same-filesystem hard link is atomic and refuses an existing destination.
            # The final name appears only after the entire file is durable.
            os.link(pending, self.root / name)
            pending.unlink()
            sync_directory(self.root)
            ref = dict(format=SNAPSHOT_FORMAT, artifact=name, owner=self.owner,
                       identity=self.identity, kind=kind, table=table, rows=count,
                       bytes=size, sha256=sha.hexdigest())
            self.artifacts.append(ref)
            return ref


def streamed_rows(db, statement):
    """No transaction control; mappings avoid populating the ORM identity map."""
    result = db.execute(statement.execution_options(
        stream_results=True, yield_per=SNAPSHOT_FETCH_ROWS, max_row_buffer=SNAPSHOT_FETCH_ROWS))
    try:
        for partition in result.mappings().partitions(SNAPSHOT_FETCH_ROWS):
            yield from partition
    finally:
        result.close()


def capture_rows(db, statement, transform, kind, table):
    require(ACTIVE_SNAPSHOTS is not None, "R6_SNAPSHOT_REQUIRED")
    source = streamed_rows(db, statement)
    try:
        return ACTIVE_SNAPSHOTS.create((transform(dict(row)) for row in source), kind, table)
    finally:
        source.close()


def candidate_row(row):
    row = normalize(row)
    for key in ("row_data", "base_row"):
        if row[key] is not None:
            row[key] = normalize_row(row[key])
    return row


def validate_snapshot_tree(value, root, owner, identity):
    if snapshot_ref(value):
        require(value.get("owner") == owner and value.get("identity") == identity,
                "R6_SNAPSHOT_BINDING")
        for _ in snapshot_rows(value, root):
            pass
    elif type(value) is dict:
        for child in value.values():
            validate_snapshot_tree(child, root, owner, identity)
    elif type(value) is list:
        for child in value:
            validate_snapshot_tree(child, root, owner, identity)


def validate_snapshot_case(value, target, admission, current=False):
    version = value.get("snapshot_format")
    if version is None:
        require(not current, "R6_INLINE_NEW_CASE_FORBIDDEN")
        return  # Explicit legacy inline compatibility, for historical review only.
    require(version == SNAPSHOT_FORMAT, "R6_SNAPSHOT_VERSION")
    identity = phase_identity(target, admission, value["tier"], value["version"],
                              value["scenario"], "initial")
    require(value.get("snapshot_identity") == identity
            and value.get("snapshot_owner") == target.name, "R6_SNAPSHOT_BINDING")
    registry = value.get("snapshot_artifacts")
    require(type(registry) is list and 0 < len(registry) <= EVENT_LIMIT
            and all(snapshot_ref(ref) for ref in registry), "R6_SNAPSHOT_REGISTRY")
    names = [ref.get("artifact") for ref in registry]
    require(all(type(name) is str for name in names) and len(names) == len(set(names)),
            "R6_SNAPSHOT_DUPLICATE_ARTIFACT")
    registered = {ref["artifact"]: ref for ref in registry}
    validate_snapshot_tree(value, target.parent, target.name, identity)
    validate_snapshot_output(value.get("output"), target.parent, target.name, identity)
    for ref in value["output"].values():
        require(registered.get(ref["artifact"]) == ref, "R6_SNAPSHOT_UNREGISTERED")
    for item in value.get("candidate_snapshots", []):
        ref = item.get("snapshot")
        require(snapshot_ref(ref) and ref.get("kind") == "candidate"
                and ref.get("table") == "all_candidates"
                and (item.get("rows"), item.get("sha256")) == (ref["rows"], ref["sha256"]),
                "R6_SNAPSHOT_CANDIDATE")
        require(registered.get(ref["artifact"]) == ref, "R6_SNAPSHOT_UNREGISTERED")


def validate_snapshot_output(value, root, owner, identity):
    require(type(value) is dict and set(value) == PUBLIC_SNAPSHOT_TABLES, "R6_SNAPSHOT_OUTPUT")
    for table, ref in value.items():
        require(snapshot_ref(ref) and ref.get("kind") == "published"
                and ref.get("table") == table, "R6_SNAPSHOT_OUTPUT")
    validate_snapshot_tree(value, root, owner, identity)


def snapshot_read_scope(function):
    @wraps(function)
    def observed(output, *args, **kwargs):
        global SNAPSHOT_ROOT
        previous, SNAPSHOT_ROOT = SNAPSHOT_ROOT, output.parent
        try:
            return function(output, *args, **kwargs)
        finally:
            SNAPSHOT_ROOT = previous
    return observed


def phase_identity(output, admission, tier, version, scenario, attempt):
    return digest([output.name, digest(admission), tier, version, scenario, attempt])


class PhaseDiagnostics:
    """Exclusive bounded files; SQL callbacks receive counters only, never SQL or binds."""

    def __init__(self, output, identity, attempt="initial", clock=perf_counter):
        require(attempt in {"initial", "recovery", "cleanup"}, "R6_PHASE_ATTEMPT")
        require(re.fullmatch(r"[0-9a-f]{64}", identity), "R6_PHASE_IDENTITY")
        self.output, self.identity, self.attempt, self.clock = output, identity, attempt, clock
        self.started, self.last_sample = clock(), 0.0
        self.sequence, self.previous, self.stack = 0, "0" * 64, []
        self.counts = dict(sql_count=0, sql_seconds=0.0, sql_inflight=0,
                           batch_count=0, batch_rows=0, job_count=0)
        self.samples, self.broken, self.lock = {}, False, RLock()

    def emit(self, phase, edge, observation=None):
        with self.lock:
            require(not self.broken and self.sequence < EVENT_LIMIT, "R6_PHASE_LIMIT_OR_FAILURE")
            try:
                require(phase in PHASES and edge in {"BEGIN", "END", "FAIL", "PROGRESS"},
                        "R6_PHASE_CODE")
                require(set(self.counts) == {"sql_count", "sql_seconds", "sql_inflight",
                        "batch_count", "batch_rows", "job_count"}, "R6_PHASE_COUNTER")
                for key, count in self.counts.items():
                    require(type(count) is (float if key == "sql_seconds" else int)
                            and math.isfinite(count) and 0 <= count <= 2**63-1,
                            "R6_PHASE_COUNTER")
                value = dict(identity=self.identity, sequence=self.sequence + 1,
                             previous=self.previous, phase=phase, edge=edge,
                             elapsed=self.clock()-self.started, **self.counts)
                if observation is not None:
                    validate_job_observation(observation, phase, edge, self.counts["job_count"])
                    value["observation"] = observation
                require(len(canonical(value)) + 1 <= EVENT_BYTES, "R6_PHASE_SIZE")
                path = self.output.with_name(
                    f"{self.output.stem}.phase-{self.attempt}-{self.sequence+1:04d}.json")
                write_new(path, value)
            except BaseException:
                self.broken = True
                raise
            self.sequence += 1
            self.previous = digest(value)

    @contextmanager
    def phase(self, name, stride=1):
        require(name in PHASES and type(stride) is int and stride > 0, "R6_PHASE_NAME")
        with self.lock:
            require(not self.broken and self.sequence < EVENT_LIMIT, "R6_PHASE_LIMIT_OR_FAILURE")
            self.samples[name] = self.samples.get(name, 0) + 1
            sampled = (self.samples[name]-1) % stride == 0
            if sampled:
                self.emit(name, "BEGIN")
                self.stack.append(name)
        try:
            yield
        except (TimeoutError, subprocess.TimeoutExpired):
            # A deadline is not evidence that the operation returned or failed in the DB.
            # Keep every enclosing BEGIN open, exactly as for a killed child.
            raise
        except BaseException:
            if sampled:
                with self.lock:
                    self.emit(name, "FAIL")
                    self.stack.pop()
            raise
        else:
            if sampled:
                with self.lock:
                    self.emit(name, "END")
                    self.stack.pop()

    def sql_start(self):
        with self.lock:
            require(not self.broken and self.sequence < EVENT_LIMIT, "R6_PHASE_LIMIT_OR_FAILURE")
            self.counts["sql_count"] += 1
            self.counts["sql_inflight"] += 1
            elapsed = self.clock()-self.started
            if self.stack and (self.counts["sql_count"] == 1 or (
                    self.counts["sql_count"] % 256 == 0 and elapsed-self.last_sample >= 5)):
                self.emit(self.stack[-1], "PROGRESS")
                self.last_sample = elapsed

    def sql_end(self, seconds):
        with self.lock:
            require(not self.broken and self.sequence < EVENT_LIMIT, "R6_PHASE_LIMIT_OR_FAILURE")
            require(math.isfinite(seconds) and seconds >= 0, "R6_PHASE_SQL_TIME")
            self.counts["sql_seconds"] += seconds
            self.counts["sql_inflight"] -= 1


def diagnosed(name, stride=1):
    def decorate(function):
        @wraps(function)
        def observed(*args, **kwargs):
            require(ACTIVE_DIAGNOSTICS is not None, "R6_PHASE_REQUIRED")
            if name == "worker_job":
                ACTIVE_DIAGNOSTICS.counts["job_count"] += 1
            with ACTIVE_DIAGNOSTICS.phase(name, stride):
                return function(*args, **kwargs)
        return observed
    return decorate


def validate_job_observation(value, phase, edge, ordinal):
    """Only terminal enums from the existing independent job/ledger observation."""
    require(phase == "worker_job" and edge == "PROGRESS" and 1 <= ordinal <= 3
            and type(value) is dict and set(value) == {"status", "publication"}
            and (value["status"], value["publication"]) in {
                ("SUCCESS", "PUBLISHED"), ("FAILED", "ABORTED"), ("CANCELLED", "ABORTED")},
            "R6_PHASE_JOB_OBSERVATION")


def instrument_recalculation_stages(stack, recalculation):
    """Patch only the runner's child scope, at the actual service call boundaries."""
    for name, attribute in (("trade_status", "TradeStatusService"), ("market", "MarketService"),
                            ("sector", "SectorService"), ("theme", "ThemeFactorService"),
                            ("trend_states", "TrendService"),
                            ("opportunity", "OpportunityService")):
        service = getattr(recalculation, attribute)
        stack.enter_context(patch.object(service, "recalc", diagnosed(name)(service.recalc)))
    stack.enter_context(patch.object(recalculation, "validate_cross_table_range",
        diagnosed("cross_table_quality")(recalculation.validate_cross_table_range)))


def case_diagnostics(function):
    @wraps(function)
    def observed(tier, scenario, version, admission, output, recovery=None):
        global ACTIVE_DIAGNOSTICS, ACTIVE_SNAPSHOTS, SNAPSHOT_ROOT
        previous = ACTIVE_DIAGNOSTICS
        previous_store, previous_root = ACTIVE_SNAPSHOTS, SNAPSHOT_ROOT
        attempt = "recovery" if recovery is not None else "initial"
        identity = phase_identity(output, admission, tier, version, scenario, attempt)
        ACTIVE_DIAGNOSTICS = PhaseDiagnostics(output, identity, attempt)
        try:
            SNAPSHOT_ROOT = output.parent
            ACTIVE_SNAPSHOTS = SnapshotStore(output.parent, output.name, phase_identity(
                output, admission, tier, version, scenario, "initial"))
            return function(tier, scenario, version, admission, output, recovery)
        finally:
            ACTIVE_DIAGNOSTICS = previous
            ACTIVE_SNAPSHOTS, SNAPSHOT_ROOT = previous_store, previous_root
    return observed


def read_phases(output, identity, attempt="initial"):
    """Return only a validated prefix; invalid/missing/unfinished logs cannot admit success."""
    summary = dict(classification="MISSING", events=0, last_phase=None, last_edge=None,
                   elapsed=0.0, sql_count=0, sql_seconds=0.0, sql_inflight=0,
                   batch_count=0, batch_rows=0, job_count=0, chain_sha256="0" * 64)
    previous, stack, failed, root_failed, roots = "0" * 64, [], False, False, []
    jobs, job, stage_index, instrumented, stage_failed = [], None, -1, False, False
    prefix_jobs, prefix_stack = [], []
    extended = False
    first_job = True
    root_order = (["cleanup"] if attempt == "cleanup" else [
        "bootstrap", "owned_database", "migration", "fixture",
        "recovery" if attempt == "recovery" else "seed", "workload", "result_verification"])
    try:
        require(attempt in {"initial", "recovery", "cleanup"}, "R6_PHASE_ATTEMPT")
        # Bounded iteration/read, including corrupt foreign files and dangling symlinks.
        paths = []
        for path in output.parent.glob(f"{output.stem}.phase-{attempt}-*.json"):
            paths.append(path)
            require(len(paths) <= EVENT_LIMIT, "R6_PHASE_LIMIT")
        for index, path in enumerate(sorted(paths), 1):
            require(not root_failed, "R6_PHASE_ROOT_FAILED")
            require(path.name == f"{output.stem}.phase-{attempt}-{index:04d}.json"
                    and not path.is_symlink(), "R6_PHASE_FILE")
            with path.open("rb") as stream:
                raw = stream.read(EVENT_BYTES+1)
            require(len(raw) <= EVENT_BYTES, "R6_PHASE_SIZE")
            value = json.loads(raw)
            require(raw == canonical(value) + b"\n", "R6_PHASE_ENCODING")
            require(type(value) is dict and set(value) - {"observation"} == {
                "identity", "sequence", "previous", "phase", "edge", "elapsed", "sql_count",
                "sql_seconds", "sql_inflight", "batch_count", "batch_rows", "job_count"},
                "R6_PHASE_SCHEMA")
            require(value["identity"] == identity and type(value["sequence"]) is int
                    and value["sequence"] == index and value["previous"] == previous
                    and value["phase"] in PHASES and value["edge"] in {
                        "BEGIN", "END", "FAIL", "PROGRESS"}, "R6_PHASE_CHAIN")
            for key in ("elapsed", "sql_seconds"):
                require(type(value[key]) in (int, float) and math.isfinite(value[key])
                        and summary[key] <= value[key] <= 10**12, "R6_PHASE_COUNTER")
            for key in ("sql_count", "batch_count", "batch_rows", "job_count", "sql_inflight"):
                require(type(value[key]) is int and 0 <= value[key] <= 2**63-1
                        and (key == "sql_inflight" or value[key] >= summary[key]),
                        "R6_PHASE_COUNTER")
            require(value["job_count"] <= 3 and value["sql_inflight"] <= value["sql_count"]
                    and value["batch_rows"] <= 500 * value["batch_count"], "R6_PHASE_COUNTER")
            phase, edge, ordinal = value["phase"], value["edge"], value["job_count"]
            if phase == "worker_job" and edge == "BEGIN":
                if first_job:
                    require(ordinal in {0, 1}, "R6_PHASE_JOB_IDENTITY")
                    extended, first_job = ordinal == 1, False
                if extended:
                    require(ordinal == len(jobs) + 1, "R6_PHASE_JOB_IDENTITY")
                job = dict(job_count=ordinal, start_elapsed=value["elapsed"], end_elapsed=None,
                           outcome="UNKNOWN")
                jobs.append(job)
                stage_index, instrumented, stage_failed = -1, False, False
            if not first_job and not extended and phase in BUSINESS_STAGES:
                require(phase == "factor", "R6_PHASE_LEGACY_STAGE")
            if extended and phase in BUSINESS_STAGES:
                instrumented = True
                require("worker_job" in stack, "R6_PHASE_JOB_IDENTITY")
            if extended and "worker_job" in stack:
                require(job is not None and 1 <= ordinal <= 3 and ordinal == job["job_count"],
                        "R6_PHASE_JOB_IDENTITY")
                require(ordinal == len(jobs), "R6_PHASE_JOB_IDENTITY")
            if extended and phase in BUSINESS_STAGES and edge == "BEGIN":
                rank = BUSINESS_STAGES.index(phase)
                require(rank == stage_index + 1 or (
                    rank == stage_index and phase in {"factor", "theme", "opportunity"}),
                    "R6_PHASE_STAGE_ORDER")
                stage_index = rank
            if phase in BUSINESS_STAGES and edge == "FAIL":
                stage_failed = True
            if "observation" in value:
                validate_job_observation(value["observation"], phase, edge, ordinal)
                require(extended and job is not None and job["outcome"] == "UNKNOWN"
                        and ordinal == job["job_count"] == len(jobs), "R6_PHASE_JOB_IDENTITY")
                require(value["observation"]["status"] != "SUCCESS" or (
                    instrumented and not stage_failed and stage_index == len(BUSINESS_STAGES)-1),
                    "R6_PHASE_STAGE_MISSING")
                job.update(outcome=value["observation"]["status"],
                           publication=value["observation"]["publication"])
            if value["edge"] == "BEGIN":
                if not stack:
                    require(len(roots) < len(root_order)
                            and value["phase"] == root_order[len(roots)], "R6_PHASE_ORDER")
                    roots.append(value["phase"])
                else:
                    allowed = {"workload": {"worker_job"}, "worker_job": {
                        "factor", "candidate_store", "publication"}, "factor": {"candidate_store"}}
                    allowed["worker_job"].update(BUSINESS_STAGES)
                    allowed.update({stage: {"candidate_store"} for stage in BUSINESS_STAGES})
                    allowed.update(publication={"publication_observer", "candidate_snapshot",
                                                "publication_gate", "original_finish"},
                                   publication_gate={"original_finish"})
                    require(value["phase"] in allowed.get(stack[-1], set()), "R6_PHASE_ORDER")
                stack.append(value["phase"])
            else:
                require(stack and stack[-1] == value["phase"], "R6_PHASE_ORDER")
                root_failed = len(stack) == 1 and value["edge"] == "FAIL"
                if value["edge"] != "PROGRESS":
                    stack.pop()
                if phase == "worker_job" and edge in {"END", "FAIL"}:
                    require(not extended or edge == "FAIL" or job["outcome"] != "UNKNOWN",
                            "R6_PHASE_JOB_OBSERVATION_MISSING")
                    job["end_elapsed"] = value["elapsed"]
                failed = failed or value["edge"] == "FAIL"
            previous = digest(value)
            summary.update(events=index, last_phase=value["phase"], last_edge=value["edge"],
                           chain_sha256=previous,
                           **{key: value[key] for key in summary if key in value})
            prefix_jobs, prefix_stack = [dict(item) for item in jobs], list(stack)
        if paths:
            complete = (not extended or all(item["outcome"] != "UNKNOWN" for item in jobs)) and (
                not root_failed and not stack and roots == root_order) and not summary[
                "sql_inflight"] and (
                summary["last_edge"] == "END") and (
                summary["last_phase"] == ("cleanup" if attempt == "cleanup"
                                          else "result_verification"))
            summary["classification"] = "COMPLETE" if complete else "PARTIAL"
            if not complete and not failed and not any(summary[key] for key in (
                    "sql_count", "batch_count", "job_count")):
                summary["classification"] = "ZERO_PROGRESS"
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        summary["classification"] = "INVALID"
        jobs, stack = prefix_jobs, prefix_stack
    # Historical parent records compare this summary byte-for-byte. Keep their
    # shape unchanged; only a first worker BEGIN at ordinal 1 exposes the extension.
    if extended:
        summary.update(jobs=jobs, open_phases=list(stack))
    return summary


def case_phase_report(target, admission, tier, version, scenario):
    return {attempt: read_phases(target, phase_identity(
        target, admission, tier, version, scenario, attempt), attempt)
        for attempt in ("initial", "recovery")}


def require_case_phases(report, recovered):
    initial, recovery = report["initial"], report["recovery"]
    lifecycle_require(initial["classification"] == ("PARTIAL" if recovered else "COMPLETE"),
                      "R6_PHASE_INCOMPLETE")
    if recovered:
        lifecycle_require(initial["last_phase"] in {"publication", "publication_gate"}
                          and initial["last_edge"] == "BEGIN"
                          and recovery["classification"] == "COMPLETE", "R6_PHASE_INCOMPLETE")
    else:
        lifecycle_require(recovery["classification"] == "MISSING", "R6_PHASE_FOREIGN_ATTEMPT")


def track_phase_sql(engine, diagnostics):
    from sqlalchemy import event

    def before(conn, cursor, statement, parameters, context, many):
        context.r6_phase_started = perf_counter()
        diagnostics.sql_start()

    def complete(context):
        started = getattr(context, "r6_phase_started", None)
        if started is not None:
            context.r6_phase_started = None
            diagnostics.sql_end(perf_counter()-started)

    def after(conn, cursor, statement, parameters, context, many):
        complete(context)

    def failed(context):
        if context.execution_context is not None:
            complete(context.execution_context)

    event.listen(engine, "before_cursor_execute", before)
    event.listen(engine, "after_cursor_execute", after)
    event.listen(engine, "handle_error", failed)


class LifecycleError(ValueError):
    """Safe fixed code; an ambiguous drop is never retried automatically."""


def lifecycle_require(condition, code):
    if not condition:
        raise LifecycleError(code)


def install_backend_path(path=BACKEND):
    lifecycle_require(not path.is_symlink() and path.is_dir()
                      and (path / "app").is_dir() and not (path / "app").is_symlink()
                      and (path / "app" / "__init__.py").is_file()
                      and not (path / "app" / "__init__.py").is_symlink(),
                      "R6_BACKEND_PATH")
    value = str(path)
    sys.path[:] = [value, *(item for item in sys.path if item != value)]


def child_environment():
    return {**os.environ, "PYTHONPATH": "/workspace/backend"}


def safe_child_failure(stage, error, correlation):
    lifecycle_require(stage in STAGES, "R6_DIAGNOSTIC_STAGE")
    name = type(error).__name__
    if name not in SAFE_EXCEPTIONS or type(error).__module__ not in {"builtins", __name__}:
        name = "OtherException"
    return dict(status="CHILD_FAILED", stage=stage, exception_class=name,
                command_correlation=correlation)


def read_child_failure(path, correlation):
    try:
        lifecycle_require(not path.is_symlink() and path.is_file(), "R6_DIAGNOSTIC_MISSING")
        value = json.loads(path.read_bytes())
        lifecycle_require(type(value) is dict and set(value) == {
            "status", "stage", "exception_class", "command_correlation"}
            and value["status"] == "CHILD_FAILED" and value["stage"] in STAGES
            and value["exception_class"] in SAFE_EXCEPTIONS | {"OtherException"}
            and value["command_correlation"] == correlation, "R6_DIAGNOSTIC_INVALID")
        return {"child_stage": value["stage"], "child_exception_class": value["exception_class"]}
    except (OSError, ValueError, TypeError, KeyError):
        return {"child_stage": "DIAGNOSTIC_UNAVAILABLE", "child_exception_class": "UNKNOWN"}


def owned_name(name):
    lifecycle_require(type(name) is str and re.fullmatch(r"r6_[0-9a-f]{32}_test", name),
                      "R6_OWNED_DB_NAME")
    return name


def new_intent(name, admission, tier, version, scenario, base, token=None):
    name = owned_name(name)
    token = uuid4().hex if token is None else token
    intent = dict(database=name, owner_token=token, head=HEAD, marker=MARKER,
                  admission_sha256=digest(admission), owner_role=OWNER_ROLE,
                  tier=tier, version=version, scenario=scenario, base_before=base)
    validate_intent(intent, name, admission, tier, version, scenario)
    lifecycle_require(name not in base["databases"], "R6_DB_PREEXISTS")
    return intent


def validate_intent(intent, name, admission, tier, version, scenario):
    lifecycle_require(type(intent) is dict and set(intent) == {
        "database", "owner_token", "head", "marker", "admission_sha256", "owner_role",
        "tier", "version", "scenario", "base_before"}, "R6_INTENT_FIELDS")
    owned_name(name)
    lifecycle_require(intent["database"] == name and intent["head"] == HEAD
                      and intent["marker"] == MARKER and intent["owner_role"] == OWNER_ROLE
                      and intent["admission_sha256"] == digest(admission)
                      and (intent["tier"], intent["version"], intent["scenario"])
                      == (tier, version, scenario), "R6_INTENT_MISMATCH")
    lifecycle_require(type(intent["owner_token"]) is str
                      and re.fullmatch(r"[0-9a-f]{32}", intent["owner_token"]),
                      "R6_OWNER_TOKEN")
    lifecycle_require(UUID(intent["owner_token"]).version == 4, "R6_OWNER_TOKEN")
    base = intent["base_before"]
    lifecycle_require(type(base) is dict and set(base) == {"databases", "counts"}
                      and type(base["databases"]) is list and type(base["counts"]) is dict
                      and all(type(item) is str for item in base["databases"])
                      and len(base["databases"]) == len(set(base["databases"]))
                      and base["databases"] == sorted(base["databases"])
                      and name not in base["databases"], "R6_INTENT_INVENTORY")


def marker_value(intent):
    return {key: intent[key] for key in ("database", "owner_token", "head", "marker", "owner_role")}


def verify_marker(intent, observed):
    lifecycle_require(type(observed) is dict and set(observed) == {
        "database", "owner_token", "head", "marker", "owner_role", "current_database",
        "current_role", "oid"}, "R6_MARKER_MISSING")
    lifecycle_require({k: observed[k] for k in marker_value(intent)} == marker_value(intent)
                      and observed["current_database"] == intent["database"]
                      and observed["current_role"] == intent["owner_role"]
                      and type(observed["oid"]) is int and observed["oid"] > 0,
                      "R6_MARKER_MISMATCH")


def creation_proof(intent, marker):
    verify_marker(intent, marker)
    return dict(database=intent["database"], oid=marker["oid"], intent_sha256=digest(intent),
                admission_sha256=intent["admission_sha256"], marker_sha256=digest(marker))


def verify_creation_proof(intent, marker, proof):
    lifecycle_require(proof == creation_proof(intent, marker), "R6_CREATION_PROOF_MISMATCH")


def validate_recovery_intent(intent, recovery, admission, tier, version, scenario, audit, marker,
                             proof):
    lifecycle_require(type(recovery) is dict and type(recovery.get("claim")) is dict
                      and "database" in recovery["claim"], "R6_RECOVERY_INTENT")
    name = recovery["claim"]["database"]
    validate_intent(intent, name, admission, tier, version, scenario)
    verify_marker(intent, marker)
    verify_creation_proof(intent, marker, proof)
    base = intent["base_before"]
    lifecycle_require(audit["counts"] == base["counts"]
                      and audit["databases"] == sorted([*base["databases"], name]),
                      "R6_RECOVERY_AUDIT")


def create_owned_database(connection, intent):
    """Only a verified fresh name; unknown CREATE outcome is never treated as safe cleanup."""
    from sqlalchemy import text

    name = owned_name(intent["database"])
    lifecycle_require(name not in intent["base_before"]["databases"], "R6_DB_PREEXISTS")
    connection.execute(text(f'CREATE DATABASE "{name}"'))


def initialize_owner_marker(engine, intent):
    """Marker/guards are created only inside the new DB and before any migration."""
    from sqlalchemy import text

    with engine.begin() as db:
        db.execute(text("""CREATE TABLE public.r6_owned_database_marker (
            singleton integer PRIMARY KEY CHECK (singleton=1), owner_token text NOT NULL,
            database_name text NOT NULL, head text NOT NULL, marker text NOT NULL,
            owner_role text NOT NULL)"""))
        db.execute(text("""INSERT INTO public.r6_owned_database_marker
            (singleton,owner_token,database_name,head,marker,owner_role)
            VALUES (1,:owner_token,:database,:head,:marker,:owner_role)"""), marker_value(intent))
        db.execute(text("""CREATE FUNCTION public.r6_immutable_owner_marker() RETURNS trigger
            LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'R6_IMMUTABLE_OWNER_MARKER'; END; $$"""))
        db.execute(text("""CREATE TRIGGER r6_immutable_owner_row BEFORE UPDATE OR DELETE ON
            public.r6_owned_database_marker FOR EACH ROW EXECUTE FUNCTION
            public.r6_immutable_owner_marker()"""))
        db.execute(text("""CREATE TRIGGER r6_immutable_owner_truncate BEFORE TRUNCATE ON
            public.r6_owned_database_marker FOR EACH STATEMENT EXECUTE FUNCTION
            public.r6_immutable_owner_marker()"""))


def read_owner_marker(engine):
    from sqlalchemy import text

    with engine.connect() as db:
        rows = db.execute(text("""SELECT database_name AS database,owner_token,head,marker,
            owner_role,current_database() AS current_database,current_user AS current_role,
            (SELECT oid FROM pg_database WHERE datname=current_database()) AS oid
            FROM public.r6_owned_database_marker""")).mappings().all()
        lifecycle_require(len(rows) == 1, "R6_MARKER_MISSING")
        return dict(rows[0])


def validate_cleanup_candidate(intent, prepared, admission):
    lifecycle_require(type(intent) is dict and "database" in intent, "R6_INTENT_FIELDS")
    lifecycle_require(type(prepared) is dict, "R6_CLEANUP_NOT_READY")
    validate_intent(intent, intent["database"], admission, prepared.get("tier"),
                    prepared.get("version"), prepared.get("scenario"))
    lifecycle_require(prepared.get("status") == "PASS_DIAGNOSTIC_ONLY"
                      and prepared.get("database_cleanup") == "PENDING_GROUP_VALIDATION"
                      and prepared.get("intent_sha256") == digest(intent)
                      and prepared.get("database") == intent["database"]
                      and type(prepared.get("metrics")) is dict
                      and type(prepared["metrics"].get("db_bytes")) is int
                      and prepared["metrics"]["db_bytes"] > 0, "R6_CLEANUP_NOT_READY")


def validate_completed_case(prepared):
    """A forged/partial success label alone never admits a group for cleanup."""
    scenario = prepared["scenario"]
    lifecycle_require(scenario in SCENARIOS, "R6_INCOMPLETE_CASE")
    jobs, calls, output = prepared.get("jobs"), prepared.get("calls"), prepared.get("output")
    if prepared.get("snapshot_format") is not None:
        lifecycle_require(prepared["snapshot_format"] == SNAPSHOT_FORMAT,
                          "R6_SNAPSHOT_VERSION")
        validate_snapshot_tree(prepared, SNAPSHOT_ROOT, prepared.get("snapshot_owner"),
                               prepared.get("snapshot_identity"))
    lifecycle_require(type(jobs) is list and type(calls) is dict and type(output) is dict
                      and (type(output.get("stock_factor_daily")) is list
                           or snapshot_ref(output.get("stock_factor_daily"))),
                      "R6_INCOMPLETE_CASE")
    expected = {
        "gap": [("FAILED", "ABORTED")],
        "publish": [("SUCCESS", "PUBLISHED")] * 3,
        "cancel": [("SUCCESS", "PUBLISHED"), ("CANCELLED", "ABORTED"),
                   ("SUCCESS", "PUBLISHED")],
        "failure": [("SUCCESS", "PUBLISHED"), ("FAILED", "ABORTED"),
                    ("SUCCESS", "PUBLISHED")],
        "interrupt": [("SUCCESS", "PUBLISHED")],
    }[scenario]
    lifecycle_require(all(type(job) is dict and job.get("token_matches") is True
                          and type(job.get("active_jobs")) is int and job["active_jobs"] == 0
                          for job in jobs)
                      and [(job.get("status"), job.get("publication")) for job in jobs] == expected,
                      "R6_INCOMPLETE_CASE")
    if scenario != "gap":
        snapshots = prepared.get("candidate_snapshots")
        lifecycle_require((output["stock_factor_daily"]["rows"] > 0
                           if snapshot_ref(output["stock_factor_daily"])
                           else bool(output["stock_factor_daily"]))
                          and type(calls.get("factor")) is int and calls["factor"] > 0
                          and type(calls.get("store")) is int and calls["store"] > 0
                          and type(snapshots) is list
                          and len(snapshots) >= (1 if scenario == "interrupt" else 3),
                          "R6_INCOMPLETE_CASE")
    if scenario == "interrupt":
        lifecycle_require(prepared.get("recovery")
                          == "OWNED_LOCAL_EXIT_ATOMIC_ABORT_AND_REPEAT_VERIFIED",
                          "R6_INCOMPLETE_CASE")
        probe = prepared.get("recovery_probe")
        lifecycle_require(type(probe) is dict and probe.get("job_count") == 1
                          and probe.get("interrupted_status") == "FAILED"
                          and probe.get("interrupted_publication") == "ABORTED"
                          and probe.get("repeat_reconciliation") == "ALREADY_RECONCILED"
                          and probe.get("before_sha256") == probe.get("after_sha256")
                          and probe.get("after_sha256") == output_digest(output)
                          and type(probe.get("before_sha256")) is str
                          and calls.get("before_publication") == 1, "R6_INCOMPLETE_CASE")
    try:
        validate_metrics(prepared["metrics"], config(prepared["tier"])["seconds"])
    except (KeyError, TypeError, ValueError):
        raise LifecycleError("R6_INCOMPLETE_CASE") from None


def cleanup_owned_database(intent, prepared, admission, backend):
    """Called only after all cases and pairs passed; backend never terminates sessions."""
    validate_cleanup_candidate(intent, prepared, admission)
    name = owned_name(intent["database"])
    try:
        observed = backend.marker(name)
    except Exception:
        raise LifecycleError("R6_MARKER_UNAVAILABLE") from None
    verify_marker(intent, observed)
    verify_creation_proof(intent, observed, prepared["creation_proof"])
    before = backend.audit()
    expected = intent["base_before"]
    lifecycle_require(before["counts"] == expected["counts"]
                      and before["databases"] == sorted([*expected["databases"], name]),
                      "R6_PRE_DROP_AUDIT_MISMATCH")
    lifecycle_require(backend.sessions(name) == 0, "R6_ACTIVE_SESSIONS")
    lifecycle_require(backend.prepared_transactions(name) == 0, "R6_PREPARED_TRANSACTIONS")
    lifecycle_require(backend.database_identity(name) == (observed["oid"], intent["owner_role"]),
                      "R6_DATABASE_IDENTITY_CHANGED")
    database_bytes = backend.database_size(name)
    lifecycle_require(type(database_bytes) is int and database_bytes > 0, "R6_DATABASE_SIZE")
    backend.pre_drop(dict(database=name, database_oid=observed["oid"], before=before,
                          intent_sha256=digest(intent), marker_sha256=digest(observed),
                          creation_proof_sha256=digest(prepared["creation_proof"]),
                          admission_sha256=digest(admission), db_bytes_before_drop=database_bytes,
                          db_bytes_after_workload=prepared["metrics"]["db_bytes"]))
    try:
        backend.drop(name, observed["oid"], intent["owner_role"])
    except LifecycleError:
        raise
    except Exception:
        # CREATE/DROP acknowledgement may be lost; do not claim presence or retry.
        raise LifecycleError("R6_DROP_OUTCOME_UNKNOWN") from None
    try:
        after = backend.audit()
        lifecycle_require(after["counts"] == expected["counts"]
                          and after["databases"] == expected["databases"],
                          "R6_POST_DROP_AUDIT_MISMATCH")
    except Exception:
        raise LifecycleError("R6_POST_DROP_UNVERIFIED") from None
    return dict(database=name, database_cleanup="DROPPED_VERIFIED", before=before, after=after,
                owner_token_sha256=hashlib.sha256(intent["owner_token"].encode()).hexdigest(),
                marker_proof_sha256=digest(observed), database_oid=observed["oid"],
                db_bytes_before_drop=database_bytes,
                db_bytes_after_workload=prepared["metrics"]["db_bytes"])


def source_manifest(root):
    paths = [p for folder in ("backend/app", "config", "migrations", "scripts/diagnostics")
             for p in (root / folder).rglob("*") if p.suffix in {".py", ".yaml"}]
    paths += [root / p for p in ("scripts/v14_test_database.py", "alembic.ini", "pyproject.toml")]
    require(paths and not any(p.is_symlink() for p in paths), "R6_SOURCE_LINK")
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(paths)}


def check_baseline(baseline, current):
    """Only the reviewed R4 JSON and R5 lookup diffs may separate
    the full baseline/current module.
    """
    expected = baseline.replace(
        "def _json(value):", "def _json_default(value):\n"
        "    return value.isoformat() if isinstance(value, (date, datetime)) else str(value)\n"
        "\n\ndef _json(value):")
    expected = expected.replace(
        "default=lambda x: x.isoformat() if isinstance(x, (date, datetime)) else str(x),",
        "default=_json_default,")
    for old, new in (("row_key=_json(key)", "row_key=key"),
                     ("row_data=_json(final)", "row_data=final"),
                     ("json.dumps(_json(requested), allow_nan=False)",
                      "json.dumps(requested, default=_json_default, allow_nan=False)"),
                     ("json.dumps(_json(rows), allow_nan=False)",
                      "json.dumps(rows, default=_json_default, allow_nan=False)")):
        expected = expected.replace(old, new)
    old_lookup = """LEFT JOIN LATERAL (SELECT * FROM public.data_publication_row c
              WHERE (c.publication_id,c.table_name,c.row_key) >=
                (:publication,:table_name,jsonb_build_array({key_sql}))
              AND (c.publication_id,c.table_name,c.row_key) <=
                (:publication,:table_name,jsonb_build_array({key_sql}))
              ORDER BY c.publication_id,c.table_name,c.row_key LIMIT 1) c ON true"""
    new_lookup = """LEFT JOIN public.data_publication_row c
              ON c.publication_id = :publication
              AND c.table_name = :table_name
              AND c.row_key = jsonb_build_array({key_sql})"""
    require(expected.count(old_lookup) == 1, "R6_BASELINE_LOOKUP_MISMATCH")
    expected = expected.replace(old_lookup, new_lookup)
    require(ast.dump(ast.parse(expected)) == ast.dump(ast.parse(current)),
            "R6_BASELINE_NOT_EXACT_R5_DIFF")


def preconnection(admission, tier, root, *, platform, container, cpu, memory):
    # Until host admission and its independent monitor are wired into dispatch,
    # the container's /evidence filesystem cannot establish host disk safety.
    require(tier not in ("S3", "S4"), "R6_HOST_DISK_GUARD_UNAVAILABLE")
    validate_admission(admission, tier)
    require(platform == "linux" and container and root.as_posix() == "/workspace", "R6_DOCKER_ONLY")
    require(cpu == "200000 100000" and memory == str(MEMORY), "R6_CGROUP_LIMITS")
    require(not (root / ".env").exists(), "R6_HOST_ENV_PRESENT")
    require(source_manifest(root) == admission["source_sha256"], "R6_SOURCE_CHANGED")


def write_new(path, value):
    raw = canonical(value) + b"\n"
    require(len(raw) <= SNAPSHOT_METADATA_BYTES, "R6_METADATA_SIZE")
    with path.open("xb") as output:
        output.write(raw)
        output.flush()
        os.fsync(output.fileno())
    if os.name == "posix":
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)


def normalize(value):
    if isinstance(value, dict):
        return {k: normalize(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [normalize(v) for v in value]
    return value.isoformat() if hasattr(value, "isoformat") else value


def normalize_row(value):
    return normalize({k: v for k, v in value.items() if k not in GENERATED})


def verify_pair(baseline, current):
    require(baseline["status"] == current["status"] == "PASS_DIAGNOSTIC_ONLY",
            "R6_INCOMPLETE_PAIR")
    for key in ("output", "fixture", "candidate_snapshots", "calls"):
        require(key in baseline and key in current, "R6_PAIR_FIELDS")
        compare_outputs(baseline[key], current[key])
    if baseline.get("snapshot_format") is not None or current.get("snapshot_format") is not None:
        require(baseline.get("snapshot_format") == current.get("snapshot_format")
                == SNAPSHOT_FORMAT, "R6_SNAPSHOT_PAIR_VERSION")
        compare_outputs(baseline["snapshot_artifacts"], current["snapshot_artifacts"])
    compare_outputs([normalize_row(v) for v in baseline["jobs"]],
                    [normalize_row(v) for v in current["jobs"]])


def seed(factory, tier, scenario):
    """Only a newly created UUID DB may call this; streaming inserts capped at 500."""
    from datetime import date, datetime

    from app.models import market_data as m
    from sqlalchemy import Date, DateTime, insert

    models = {model.__tablename__: model for model in vars(m).values()
              if isinstance(model, type) and hasattr(model, "__table__")}
    for table in TABLES:
        model = models[table]
        with factory() as db:
            batch = []
            for row in rows(tier, table, scenario):
                for key, value in row.items():
                    if value is not None and isinstance(model.__table__.c[key].type, DateTime):
                        row[key] = datetime.fromisoformat(value)
                    elif value is not None and isinstance(model.__table__.c[key].type, Date):
                        row[key] = date.fromisoformat(value)
                batch.append(row)
                if len(batch) == 500:
                    db.execute(insert(model), batch)
                    batch = []
            if batch:
                db.execute(insert(model), batch)
            db.commit()


def published(factory):
    from app.services.data_publication import MODELS
    from sqlalchemy import select

    result = {}
    with factory() as observer:
        for model in MODELS:
            result[model.__tablename__] = capture_rows(
                observer, select(model.__table__), normalize_row, "published", model.__tablename__)
    return result


def inject_cancel_in_primary(db, job):
    """Simulate the final cancel flag in the owner's existing transaction only."""
    from app.models.job import JobRun
    from sqlalchemy import text, update

    # Bound any external lock holder; never wait forever or commit candidate rows.
    db.execute(text("SET LOCAL lock_timeout = '1s'"))
    with db.no_autoflush:
        changed = db.execute(update(JobRun).where(
            JobRun.id == job.id, JobRun.status == "RUNNING", JobRun.worker_id == job.worker_id,
            JobRun.execution_token == job.execution_token,
        ).values(cancel_requested=True).execution_options(synchronize_session=False))
    require(changed.rowcount == 1, "R6_CANCEL_IDENTITY_CHANGED")


def recovery_probe(job_run, read_output, expected, evidence, calls):
    """One fresh job only, after the original interrupted claim was reconciled."""
    compare_outputs(expected, read_output())
    state, _ = job_run()
    require(state == ("SUCCESS", "PUBLISHED"), "R6_RECOVERY_PROBE_FAILED")
    require(len(evidence.get("jobs", [])) == 1
            and evidence["jobs"][0].get("token_matches") is True
            and evidence["jobs"][0].get("active_jobs") == 0, "R6_RECOVERY_PROBE_LINEAGE")
    require(calls["factor"] > 0 and calls["store"] > 0
            and calls["before_publication"] == 1, "R6_REAL_CHAIN_NOT_OBSERVED")
    after = read_output()
    compare_outputs(expected, after)
    evidence["recovery_probe"] = dict(job_count=1, interrupted_status="FAILED",
        interrupted_publication="ABORTED", repeat_reconciliation="ALREADY_RECONCILED",
        before_sha256=output_digest(expected), after_sha256=output_digest(after))


def execute(factory, tier, scenario, evidence, stack, recovery=None):
    """Run actual bounded Worker; wrappers observe/inject only, never compute outputs."""
    from datetime import date

    from app.models.data_publication import DataPublication, DataPublicationRow
    from app.models.job import JobRun
    from app.services import data_publication as pub
    from app.services import job_worker, recalculation
    from app.services.data_job_reconcile import RecoveryApproval, abort_confirmed_writer
    from app.services.factors.service import FactorService
    from app.services.recalculation import create_recalculation_job
    from sqlalchemy import func, select

    stack.enter_context(patch.object(job_worker, "SessionLocal", factory))

    def no_provider(*args, **kwargs):
        raise ValueError("R6_EXTERNAL_PROVIDER_FORBIDDEN")

    stack.enter_context(patch.object(job_worker, "_provider", no_provider))
    cfg = config(tier)
    original_factor, original_store = FactorService.recalc, pub.PublicationWorkspace._store_batch
    calls = dict(factor=0, store=0, staged=0, before_publication=0)
    timings = dict(factor=0.0, store=0.0, publication=0.0)
    faults = {"armed": False, "fired": False}
    before = published(factory)

    @diagnosed("factor")
    def factor(service, *args, **kwargs):
        calls["factor"] += 1
        started = perf_counter()
        try:
            return original_factor(service, *args, **kwargs)
        finally:
            timings["factor"] += perf_counter()-started

    @diagnosed("candidate_store", stride=128)
    def store(workspace, batch):
        require(len(batch) <= 500, "R6_BATCH_SHAPE")
        ACTIVE_DIAGNOSTICS.counts["batch_count"] += 1
        ACTIVE_DIAGNOSTICS.counts["batch_rows"] += len(batch)
        started = perf_counter()
        try:
            original_store(workspace, batch)
        finally:
            timings["store"] += perf_counter()-started
        calls["store"] += 1
        calls["staged"] += len(batch)
        require(len(batch) <= 500, "R6_BATCH_SHAPE")

    original_finish = pub.finish_publication

    @diagnosed("publication")
    def finish(db, job, status):
        if status == "SUCCESS":
            calls["before_publication"] += 1
            with ACTIVE_DIAGNOSTICS.phase("publication_observer"):
                compare_outputs(before, published(factory))  # Independent observer still sees A.
            with ACTIVE_DIAGNOSTICS.phase("candidate_snapshot"):
                snapshot = capture_rows(db, select(
                    DataPublicationRow.table_name, DataPublicationRow.row_key,
                    DataPublicationRow.row_data, DataPublicationRow.base_row,
                    DataPublicationRow.is_deleted).where(
                        DataPublicationRow.publication_id == job.id), candidate_row,
                    "candidate", "all_candidates")
            evidence.setdefault("candidate_snapshots", []).append(dict(
                rows=snapshot["rows"], sha256=snapshot["sha256"], snapshot=snapshot))
            with ACTIVE_DIAGNOSTICS.phase("publication_gate"):
                if faults["armed"]:
                    faults["fired"] = True
                    if scenario == "cancel":
                        inject_cancel_in_primary(db, job)
                    elif scenario == "failure":
                        raise ValueError("R6_SYNTHETIC_PREPUBLICATION_FAILURE")
                    elif scenario == "interrupt":
                        # Parent owns this bounded process; every referenced file is durable.
                        write_new(Path(evidence["interrupt_file"]), dict(
                            database=evidence["database"], job_id=str(job.id), worker=job.worker_id,
                            token=str(job.execution_token), pid=os.getpid(), before=before))
                        os._exit(86)
        started = perf_counter()
        try:
            with ACTIVE_DIAGNOSTICS.phase("original_finish"):
                return original_finish(db, job, status)
        finally:
            timings["publication"] += perf_counter()-started

    stack.enter_context(patch.object(FactorService, "recalc", factor))
    instrument_recalculation_stages(stack, recalculation)
    stack.enter_context(patch.object(pub.PublicationWorkspace, "_store_batch", store))
    stack.enter_context(patch.object(pub, "finish_publication", finish))

    @diagnosed("worker_job")
    def job_run():
        with factory() as db:
            job = create_recalculation_job(
                db, start=date.fromisoformat(cfg["start"]), end=date.fromisoformat(cfg["end"]),
                evaluate_signals=False, mode="manual")
            require(job_worker.claim_next_job(db, "r6-synthetic") == job.id, "R6_CLAIM")
            db.refresh(job)
            identity = job.id, job.worker_id, job.execution_token
            job_worker.execute_claimed_job(db, job.id, expected_worker=job.worker_id,
                                          expected_token=job.execution_token)
        with factory() as observer:
            job = observer.get(JobRun, identity[0])
            ledger = observer.get(DataPublication, identity[0])
            require(job is not None and ledger is not None, "R6_LEDGER_MISSING")
            require((job.worker_id, job.execution_token) == identity[1:]
                    and ledger.execution_token == identity[2], "R6_LINEAGE")
            require(observer.scalar(select(func.count()).select_from(JobRun).where(
                JobRun.status.in_(("RUNNING", "QUEUED")))) == 0, "R6_ACTIVE_JOB_RESIDUE")
            state = (job.status, ledger.state)
            if state == ("SUCCESS", "PUBLISHED"):
                from app.models.market_data import StockFactorDaily

                require(observer.scalar(select(func.count()).select_from(StockFactorDaily).where(
                    StockFactorDaily.calc_run_id != job.id)) == 0, "R6_FACTOR_OWNER")
            evidence.setdefault("jobs", []).append(dict(job_id=str(job.id), status=job.status,
                publication=ledger.state, row_counts=ledger.row_counts,
                token_matches=True, active_jobs=0))
            ACTIVE_DIAGNOSTICS.emit("worker_job", "PROGRESS", dict(
                status=job.status, publication=ledger.state))
        return state, identity

    if recovery is not None:
        require(scenario == "interrupt", "R6_RECOVERY_SCENARIO")
        recovery_probe(job_run, lambda: published(factory), recovery["claim"]["before"],
                       evidence, calls)
    elif scenario == "gap":
        state, _ = job_run()
        require(state == ("FAILED", "ABORTED"), "R6_GAP_NOT_REJECTED")
        compare_outputs(before, published(factory))
    else:
        state, identity = job_run()
        require(state == ("SUCCESS", "PUBLISHED"), "R6_FIRST_PUBLISH_FAILED")
        require(calls["factor"] > 0 and calls["store"] > 0, "R6_REAL_CHAIN_NOT_OBSERVED")
        before = published(factory)
        require(sum(1 for _ in snapshot_rows(before["stock_factor_daily"])) > 0,
                "R6_EMPTY_FACTORS")
        faults["armed"] = scenario != "publish"
        state, identity = job_run()
        require(state == {"publish": ("SUCCESS", "PUBLISHED"),
                          "cancel": ("CANCELLED", "ABORTED"),
                          "failure": ("FAILED", "ABORTED")}[scenario], "R6_TERMINAL_STATE")
        compare_outputs(before, published(factory))  # Idempotence or rollback preserves A.
        if scenario != "publish":
            require(faults["fired"], "R6_FAULT_NOT_REACHED")
        # Missing independent exit authority must fail before changing state.
        with factory() as db:
            approval = RecoveryApproval(*identity, "r6-review", "r6-local", "0" * 64)
            try:
                abort_confirmed_writer(db, approval)
            except ValueError as error:
                require(str(error) == "EXECUTION_UNCONFIRMED", "R6_RECOVERY_REFUSAL")
            else:
                raise ValueError("R6_UNCONFIRMED_RECOVERY_ACCEPTED")
        faults["armed"] = False
        state, _ = job_run()  # New bounded request after confirmed terminal, never replay claim.
        require(state == ("SUCCESS", "PUBLISHED"), "R6_RESTART_FAILED")
        compare_outputs(before, published(factory))
    with factory() as db:
        evidence["candidate_rows_retained"] = db.scalar(
            select(func.count()).select_from(DataPublicationRow))
    evidence["calls"] = calls
    evidence["nested_function_seconds_do_not_sum"] = timings
    evidence["output"] = published(factory)


def recover_owned_child(factory, proof):
    """Synthetic local authority only: bound to the parent's observed exited child."""
    from app.models.data_publication import DataPublication
    from app.models.job import JobRun
    from app.services.data_job_reconcile import RecoveryApproval, abort_confirmed_writer
    from sqlalchemy import select, text

    validate_exit(proof, Path(f'/proc/{proof["owned_pid"]}').exists())
    claim = proof["claim"]
    compare_outputs(claim["before"], published(factory))
    approval = RecoveryApproval(UUID(claim["job_id"]), claim["worker"], UUID(claim["token"]),
                                "r6-owned-child", "r6-local", output_digest(proof))

    class LocalAuthority:
        def verify_exit_and_commits(self, value):
            return (value == approval and not Path(f'/proc/{proof["owned_pid"]}').exists()
                    and db.scalar(text("SELECT count(*) FROM pg_stat_activity WHERE "
                        "datname=current_database() AND pid<>pg_backend_pid()")) == 0)

    with factory() as db:
        require(abort_confirmed_writer(db, approval, authority=LocalAuthority())
                == "RECONCILED_ABORTED", "R6_RECOVERY_FAILED")
    with factory() as db:
        require(abort_confirmed_writer(db, approval, authority=LocalAuthority())
                == "ALREADY_RECONCILED", "R6_RECOVERY_NOT_IDEMPOTENT")
    with factory() as db:
        require(db.get(JobRun, approval.job_id).status == "FAILED"
                and db.get(DataPublication, approval.job_id).state == "ABORTED",
                "R6_RECOVERY_STATE")
        require(not db.scalars(select(JobRun.id).where(JobRun.status.in_(("QUEUED", "RUNNING"))))
                .all(), "R6_RECOVERY_ACTIVE_JOB")
    compare_outputs(claim["before"], published(factory))


def base_audit(admin):
    from sqlalchemy import text

    with admin.connect() as db:
        return dict(databases=list(db.scalars(text("SELECT datname FROM pg_database "
            "WHERE NOT datistemplate ORDER BY datname"))), counts=dict(db.execute(text("""
            SELECT 'factor',count(*) FROM stock_factor_daily UNION ALL
            SELECT 'candidate',count(*) FROM data_publication_row UNION ALL
            SELECT 'active',count(*) FROM job_run WHERE status IN ('RUNNING','QUEUED') UNION ALL
            SELECT 'publication',count(*) FROM data_publication UNION ALL
            SELECT 'preimage',count(*) FROM data_publication_preimage UNION ALL
            SELECT 'scope',count(*) FROM data_publication_scope UNION ALL
            SELECT 'source',count(*) FROM data_publication_source""")).all()))


class DatabaseCleanupBackend:
    """Fixed base connection and one short-lived marker connection to the exact owned DB."""

    def __init__(self, admin, url, diagnostics=None):
        self.admin, self.url, self.diagnostics = admin, url, diagnostics

    def marker(self, name):
        from sqlalchemy import create_engine
        from sqlalchemy.pool import NullPool

        owned_name(name)
        engine = create_engine(self.url.set(database=name), poolclass=NullPool,
                               hide_parameters=True)
        if self.diagnostics is not None:
            track_phase_sql(engine, self.diagnostics)
        try:
            return read_owner_marker(engine)
        finally:
            engine.dispose()

    def audit(self):
        return base_audit(self.admin)

    def sessions(self, name):
        from sqlalchemy import text

        with self.admin.connect() as db:
            return db.scalar(text("SELECT count(*) FROM pg_stat_activity WHERE datname=:name"),
                             {"name": owned_name(name)})

    def prepared_transactions(self, name):
        from sqlalchemy import text

        with self.admin.connect() as db:
            return db.scalar(text("SELECT count(*) FROM pg_prepared_xacts WHERE database=:name"),
                             {"name": owned_name(name)})

    def database_identity(self, name):
        from sqlalchemy import text

        with self.admin.connect() as db:
            row = db.execute(text("SELECT oid,pg_get_userbyid(datdba) FROM pg_database "
                                  "WHERE datname=:name"), {"name": owned_name(name)}).one_or_none()
            return tuple(row) if row is not None else None

    def database_size(self, name):
        from sqlalchemy import text

        with self.admin.connect() as db:
            return db.scalar(text("SELECT pg_database_size(:name)"), {"name": owned_name(name)})

    def pre_drop(self, proof):
        write_new(self.pre_drop_path, proof)

    def drop(self, name, oid, role):
        from sqlalchemy import text

        name = owned_name(name)
        # Recheck on the AUTOCOMMIT admin connection immediately before exact DROP.
        with self.admin.connect() as db:
            row = db.execute(text("SELECT oid,pg_get_userbyid(datdba) FROM pg_database "
                                  "WHERE datname=:name"), {"name": name}).one_or_none()
            lifecycle_require(row is not None and tuple(row) == (oid, role),
                              "R6_DATABASE_IDENTITY_CHANGED")
            lifecycle_require(db.scalar(text("SELECT count(*) FROM pg_stat_activity "
                "WHERE datname=:name"), {"name": name}) == 0, "R6_ACTIVE_SESSIONS")
            lifecycle_require(db.scalar(text("SELECT count(*) FROM pg_prepared_xacts "
                "WHERE database=:name"), {"name": name}) == 0, "R6_PREPARED_TRANSACTIONS")
            db.execute(text(f'DROP DATABASE "{name}"'))


@snapshot_read_scope
def verified_group(output, admission, tier, results):
    """No cleanup until every expected case and every paired comparison is complete."""
    expected = [(round_, version, scenario) for round_, version in schedule(tier)
                for scenario in (SCENARIOS if round_ == 1 else ("publish",))]
    lifecycle_require(len(results) == len(expected), "R6_INCOMPLETE_GROUP")
    loaded, names, tokens = {}, set(), set()
    for record, (round_, version, scenario) in zip(results, expected, strict=True):
        lifecycle_require((record.get("round"), record.get("version"), record.get("scenario"))
                          == (round_, version, scenario), "R6_GROUP_ORDER")
        target = output.with_name(output.stem+f"_{round_}_{version}_{scenario}.json")
        lifecycle_require(record.get("artifact") == target.name and not target.is_symlink()
                          and not target.with_suffix(".intent.json").is_symlink()
                          and not target.with_suffix(".creation.json").is_symlink()
                          and not target.with_suffix(".pre_drop.json").exists()
                          and not target.with_suffix(".pre_drop.json").is_symlink()
                          and not target.with_suffix(".cleanup.json").exists()
                          and not target.with_suffix(".cleanup.json").is_symlink(),
                          "R6_CLEANUP_EVIDENCE_EXISTS")
        raw = metadata_bytes(target)
        lifecycle_require(record.get("sha256") == hashlib.sha256(raw).hexdigest(),
                          "R6_CASE_HASH_CHANGED")
        prepared = parse_metadata(raw)
        validate_snapshot_case(prepared, target, admission)
        intent = read_metadata(target.with_suffix(".intent.json"))
        proof = read_metadata(target.with_suffix(".creation.json"))
        lifecycle_require(prepared.get("creation_proof_sha256") == digest(proof),
                          "R6_CREATION_PROOF_MISMATCH")
        lifecycle_require(proof.get("intent_sha256") == digest(intent)
                          and proof.get("admission_sha256") == digest(admission)
                          and proof.get("database") == intent["database"]
                          and type(proof.get("oid")) is int and proof["oid"] > 0,
                          "R6_CREATION_PROOF_MISMATCH")
        prepared["creation_proof"] = proof
        validate_intent(intent, intent["database"], admission, tier, version, scenario)
        lifecycle_require(prepared.get("status") == "PASS_DIAGNOSTIC_ONLY"
                          and prepared.get("database_cleanup") == "PENDING_GROUP_VALIDATION"
                          and prepared.get("intent_sha256") == digest(intent)
                          and prepared.get("database") == intent["database"],
                          "R6_INCOMPLETE_CASE")
        validate_cleanup_candidate(intent, prepared, admission)
        validate_completed_case(prepared)
        phase_report = case_phase_report(target, admission, tier, version, scenario)
        require_case_phases(phase_report, scenario == "interrupt")
        lifecycle_require(record.get("phases") == phase_report, "R6_PHASE_CHANGED")
        if scenario == "interrupt":
            try:
                claim_path = target.with_suffix(".interrupt.json")
                exit_path = target.with_suffix(".exit.json")
                lifecycle_require(not claim_path.is_symlink() and not exit_path.is_symlink(),
                                  "R6_RECOVERY_PROOF")
                claim = read_metadata(claim_path)
                proof = read_metadata(exit_path)
                if prepared.get("snapshot_format") == SNAPSHOT_FORMAT:
                    validate_snapshot_output(claim["before"], target.parent, target.name,
                                             prepared["snapshot_identity"])
                    compare_outputs(claim["before"], prepared["output"])
                validate_exit(proof, Path(f'/proc/{proof["owned_pid"]}').exists())
                lifecycle_require(proof["claim"] == claim
                                  and claim["database"] == intent["database"]
                                  and prepared["recovery_probe"]["before_sha256"]
                                  == output_digest(claim["before"])
                                  and prepared["jobs"][0]["job_id"] != claim["job_id"]
                                  and type(record.get("total_run_wall_seconds")) in (int, float)
                                  and 0 <= record["total_run_wall_seconds"]
                                  <= config(tier)["seconds"],
                                  "R6_RECOVERY_PROOF")
            except (OSError, KeyError, TypeError, ValueError):
                raise LifecycleError("R6_RECOVERY_PROOF") from None
        lifecycle_require(intent["database"] not in names and intent["owner_token"] not in tokens,
                          "R6_DUPLICATE_OWNER")
        names.add(intent["database"])
        tokens.add(intent["owner_token"])
        loaded[(round_, version, scenario)] = (target, intent, prepared)
    for round_, version, scenario in expected:
        if version == "baseline":
            peer = (round_, "r5", scenario)
            lifecycle_require(peer in loaded, "R6_INCOMPLETE_PAIR")
            try:
                verify_pair(loaded[(round_, version, scenario)][2], loaded[peer][2])
            except (KeyError, ValueError):
                raise LifecycleError("R6_PAIR_DIVERGENCE") from None
    group = [loaded[key] for key in expected]
    initial = group[0][1]["base_before"]
    prior = []
    for _, intent, _ in group:
        lifecycle_require(intent["base_before"]["counts"] == initial["counts"]
                          and intent["base_before"]["databases"]
                          == sorted([*initial["databases"], *prior]), "R6_INVENTORY_CHAIN")
        prior.append(intent["database"])
    return group


def require_cleanup_result(result, intent):
    lifecycle_require(type(result) is dict and result.get("database_cleanup") == "DROPPED_VERIFIED"
                      and result.get("database") == intent["database"]
                      and result.get("owner_token_sha256") == hashlib.sha256(
                          intent["owner_token"].encode()).hexdigest(), "R6_CLEANUP_NOT_VERIFIED")


def failed_case_details(target, fallback_code):
    """A partial or malformed child artifact never claims that cleanup succeeded."""
    intent_path = target.with_suffix(".intent.json")
    intent_exists = intent_path.is_file() and not intent_path.is_symlink()
    outcome = "CLEANUP_BLOCKED" if intent_exists else "NOT_CREATED"
    code = fallback_code
    try:
        case = (read_metadata(target)
                if target.is_file() and not target.is_symlink() else {})
        if case.get("database_cleanup") in {
            "NOT_CREATED", "RETAINED_FOR_REVIEW", "CLEANUP_BLOCKED",
        }:
            outcome = case["database_cleanup"]
        if case.get("failure_code") in {"R6_CASE_FAILED", "R6_OWNED_DB_NAME",
                                       "R6_INTENT_MISMATCH", "R6_MARKER_MISMATCH"}:
            code = case["failure_code"]
    except (OSError, ValueError, TypeError, AttributeError):
        pass  # Preserve the conservative status; never export exception/credential text.
    return dict(database_cleanup=outcome, error_code=code,
                intent=intent_path.name if intent_exists else None)


def cleanup_group(group, admission, backend):
    """Reverse creation order preserves every intent's exact pre-run inventory."""
    lifecycle_require(bool(group), "R6_INCOMPLETE_GROUP")
    latest = group[-1][1]
    current = backend.audit()
    lifecycle_require(current["counts"] == latest["base_before"]["counts"]
                      and current["databases"] == sorted([
                          *latest["base_before"]["databases"], latest["database"]]),
                      "R6_PRE_DROP_AUDIT_MISMATCH")
    # Inspect ALL owners and sessions before the first destructive operation.
    for _, intent, prepared in group:
        validate_cleanup_candidate(intent, prepared, admission)
        validate_completed_case(prepared)
        try:
            marker = backend.marker(intent["database"])
        except Exception:
            raise LifecycleError("R6_MARKER_UNAVAILABLE") from None
        verify_marker(intent, marker)
        verify_creation_proof(intent, marker, prepared["creation_proof"])
        lifecycle_require(backend.sessions(intent["database"]) == 0, "R6_ACTIVE_SESSIONS")
        lifecycle_require(backend.prepared_transactions(intent["database"]) == 0,
                          "R6_PREPARED_TRANSACTIONS")
        lifecycle_require(backend.database_identity(intent["database"])
                          == (marker["oid"], intent["owner_role"]),
                          "R6_DATABASE_IDENTITY_CHANGED")
        size = backend.database_size(intent["database"])
        lifecycle_require(type(size) is int and size > 0, "R6_DATABASE_SIZE")
    reports = []
    for target, intent, prepared in reversed(group):
        artifact = target.with_suffix(".cleanup.json")
        try:
            backend.pre_drop_path = target.with_suffix(".pre_drop.json")
            proof_sha = (
                hashlib.sha256(metadata_bytes(target.with_suffix(".exit.json"))).hexdigest()
                if intent["scenario"] == "interrupt" else None
            )
            report = cleanup_owned_database(intent, prepared, admission, backend)
        except Exception as error:
            code = str(error) if isinstance(error, LifecycleError) else "R6_CLEANUP_EXCEPTION"
            write_new(artifact, dict(database=intent["database"],
                                     database_cleanup="CLEANUP_BLOCKED",
                                     error_code=code, intent_sha256=digest(intent)))
            raise LifecycleError(code) from None
        if proof_sha is not None:
            report["recovery_proof_sha256"] = proof_sha
        write_new(artifact, report)
        require_cleanup_result(report, intent)
        reports.append(dict(artifact=artifact.name,
                            sha256=hashlib.sha256(metadata_bytes(artifact)).hexdigest(), **report))
    return reports


def cleanup_successful_group(output, admission, tier, results, diagnostics=None):
    # Validate every immutable result and every pair before a cleanup connection exists.
    group = verified_group(output, admission, tier, results)
    require(diagnostics is not None, "R6_PHASE_REQUIRED")
    from sqlalchemy import create_engine
    from sqlalchemy.engine import URL

    password = Path("/run/secrets/pg_password").read_text()
    url = URL.create("postgresql+psycopg", username=OWNER_ROLE, password=password,
                     host="127.0.0.1", port=5432, database="ssh_stock_recovery_test")
    os.environ.update(TEST_DATABASE_URL=url.render_as_string(hide_password=False),
                      V14_TEST_INSTANCE=MARKER, V14_TEST_SYSTEM_IDENTIFIER=SYSTEM_ID)
    from scripts.v14_test_database import verified_test_url

    verified_test_url()
    admin = create_engine(url, isolation_level="AUTOCOMMIT", hide_parameters=True)
    track_phase_sql(admin, diagnostics)
    try:
        return cleanup_group(group, admission, DatabaseCleanupBackend(admin, url, diagnostics))
    finally:
        admin.dispose()


def bootstrap_app():
    """Perform the physical read-only guard before importing application settings."""
    global STAGE
    from sqlalchemy.engine import URL

    STAGE = "pg_identity"
    password = Path("/run/secrets/pg_password").read_text()
    url = URL.create("postgresql+psycopg", username="ssh_stock_test", password=password,
                     host="127.0.0.1", port=5432, database="ssh_stock_recovery_test")
    os.environ.update(TEST_DATABASE_URL=url.render_as_string(hide_password=False),
                      DATABASE_URL=url.render_as_string(hide_password=False),
                      V14_TEST_INSTANCE=MARKER, V14_TEST_SYSTEM_IDENTIFIER=SYSTEM_ID,
                      TUSHARE_TOKEN="synthetic-r6", LLM_ENABLED="false", APP_ENV="test",
                      FACTOR_INPUT_REUSE_ENABLED="false", RAW_PREFLIGHT_BATCH_ENABLED="false",
                      FACTOR_CPU_OPTIMIZATION_ENABLED="false", AB_MERGE_READ_ENABLED="false")
    from scripts.v14_test_database import verified_test_url

    verified_test_url()
    STAGE = "app_import_settings"
    install_backend_path()
    from app.core.config import get_settings
    from app.models import data_publication, job, market_data
    from app.services import data_job_reconcile, job_worker, recalculation
    from app.services import data_publication as pub
    from app.services.factors.service import FactorService

    require(all((data_publication, job, market_data, data_job_reconcile, pub, job_worker,
                 recalculation, FactorService)), "R6_APP_IMPORTS")
    require(tuple(get_settings().strategy["benchmark"]["market_indices"])
            == (INDICES[1], INDICES[0], INDICES[2]), "R6_BENCHMARK_CONFIG")
    return url, pub


def preflight_only(tier, admission, output):
    bootstrap_app()
    write_new(output, dict(status="PREFLIGHT_ONLY_PASS_REVIEW_REQUIRED", tier=tier,
                           head=HEAD, admission_sha256=digest(admission)))


@case_diagnostics
def run_case(tier, scenario, version, admission, output, recovery=None):
    """Only called in a bounded child after admission; all failures preserve its new DB."""
    global STAGE
    import resource

    if recovery is not None:
        require(scenario == "interrupt", "R6_RECOVERY_SCENARIO")
        validate_exit(recovery, Path(f'/proc/{recovery["owned_pid"]}').exists())
        validate_snapshot_output(recovery["claim"]["before"], output.parent, output.name,
                                 ACTIVE_SNAPSHOTS.identity)

    from alembic import command
    from alembic.config import Config
    from alembic.script import ScriptDirectory
    from sqlalchemy import create_engine, event, text
    from sqlalchemy.orm import sessionmaker

    with ACTIVE_DIAGNOSTICS.phase("bootstrap"):
        url, pub = bootstrap_app()
    STAGE = "child_workload"
    admin = create_engine(url, isolation_level="AUTOCOMMIT", hide_parameters=True)
    track_phase_sql(admin, ACTIVE_DIAGNOSTICS)
    name = recovery["claim"]["database"] if recovery is not None else "r6_" + uuid4().hex + "_test"
    require(re.fullmatch(r"r6_[0-9a-f]{32}_test", name), "R6_OWNED_DB_NAME")
    evidence = dict(status="INCOMPLETE", tier=tier, version=version, scenario=scenario,
                    database=name, head=HEAD, worktree="DIRTY", admission_sha256=digest(admission),
                    candidate_snapshots=[], database_cleanup="NOT_CREATED")
    evidence.update(snapshot_format=SNAPSHOT_FORMAT, snapshot_owner=output.name,
                    snapshot_identity=ACTIVE_SNAPSHOTS.identity)
    evidence["interrupt_file"] = str(output.with_suffix(".interrupt.json"))
    phases = {}
    phase_start = perf_counter()
    try:
        with ACTIVE_DIAGNOSTICS.phase("owned_database"):
            audit_before = base_audit(admin)
            evidence["base_before"] = audit_before
            intent_path = output.with_suffix(".intent.json")
            if recovery is None:
                intent = new_intent(name, admission, tier, version, scenario, audit_before)
                write_new(intent_path, intent)  # Exclusive and durable before CREATE.
            else:
                intent = read_metadata(intent_path)
                validate_intent(intent, name, admission, tier, version, scenario)
                require(recovery["claim"]["database"] == intent["database"], "R6_RECOVERY_INTENT")
                require(audit_before["counts"] == intent["base_before"]["counts"]
                        and audit_before["databases"]
                        == sorted([*intent["base_before"]["databases"], name]), "R6_RECOVERY_AUDIT")
                evidence["database_cleanup"] = "RETAINED_FOR_REVIEW"
            evidence["intent_sha256"] = digest(intent)
            with admin.connect() as db:
                require(db.scalar(text("SELECT version_num FROM alembic_version"))
                        == "0058_data_publication", "R6_BASE_MIGRATION")
                if recovery is None:
                    evidence["database_cleanup"] = "CLEANUP_BLOCKED"
                    create_owned_database(db, intent)
                    evidence["database_cleanup"] = "RETAINED_FOR_REVIEW"
            engine = create_engine(url.set(database=name), hide_parameters=True)
            try:
                track_phase_sql(engine, ACTIVE_DIAGNOSTICS)
                if recovery is None:
                    initialize_owner_marker(engine, intent)
                marker = read_owner_marker(engine)
                if recovery is None:
                    verify_marker(intent, marker)
                    proof = creation_proof(intent, marker)
                    write_new(output.with_suffix(".creation.json"), proof)
                else:
                    proof_path = output.with_suffix(".creation.json")
                    lifecycle_require(not proof_path.is_symlink(), "R6_CREATION_PROOF_MISMATCH")
                    proof = read_metadata(proof_path)
                    validate_recovery_intent(intent, recovery, admission, tier, version, scenario,
                                             audit_before, marker, proof)
                evidence["creation_proof_sha256"] = digest(proof)
            except BaseException:
                engine.dispose()
                raise
        try:
            with ACTIVE_DIAGNOSTICS.phase("migration"), engine.begin() as connection:
                cfg = Config("alembic.ini")
                cfg.attributes["connection"] = connection
                require(set(ScriptDirectory.from_config(cfg).get_heads())
                        == {"0058_data_publication"},
                        "R6_MIGRATION_HEAD")
                if recovery is None:
                    command.upgrade(cfg, "head")
                require(connection.scalar(text("SELECT version_num FROM alembic_version"))
                        == "0058_data_publication", "R6_CASE_MIGRATION")
            phases["database_and_migration"] = perf_counter()-phase_start
            factory = sessionmaker(bind=engine, expire_on_commit=False)
            phase_start = perf_counter()
            with ACTIVE_DIAGNOSTICS.phase("fixture"):
                evidence["fixture"] = fixture_identity(tier, scenario)
            phases["fixture_hash"] = perf_counter()-phase_start
            phase_start = perf_counter()
            if recovery is None:
                with ACTIVE_DIAGNOSTICS.phase("seed"):
                    seed(factory, tier, scenario)
            else:
                with ACTIVE_DIAGNOSTICS.phase("recovery"):
                    recover_owned_child(factory, recovery)
                evidence["recovery"] = "OWNED_LOCAL_EXIT_ATOMIC_ABORT_AND_REPEAT_VERIFIED"
            phases["seed_or_recovery"] = perf_counter()-phase_start
            sql = {"count": 0, "seconds": 0.0, "failures": 0, "categories": {}}

            def before(conn, cursor, statement, parameters, context, many):
                context.r6_started = perf_counter()
                sql["count"] += 1
                category = statement.lstrip().split(None, 1)[0].upper()
                sql["categories"][category] = sql["categories"].get(category, 0)+1

            def after(conn, cursor, statement, parameters, context, many):
                sql["seconds"] += perf_counter() - context.r6_started

            def failed(context):
                sql["failures"] += 1
                execution = context.execution_context
                if execution is not None and hasattr(execution, "r6_started"):
                    sql["seconds"] += perf_counter()-execution.r6_started

            event.listen(engine, "before_cursor_execute", before)
            event.listen(engine, "after_cursor_execute", after)
            event.listen(engine, "handle_error", failed)
            with ExitStack() as stack:
                if version == "baseline":
                    source = subprocess.check_output([
                        "git", "-c", "safe.directory=/workspace", "show", HEAD+":"+PUBLICATION],
                        cwd="/workspace", text=True, encoding="utf-8", timeout=10)
                    check_baseline(source, Path(PUBLICATION).read_text(encoding="utf-8"))
                    namespace = {"__name__": "r6_baseline_publication"}
                    exec(compile(source, "<r6-pinned-baseline>", "exec"), namespace)
                    for method in ("upsert", "delete_keys", "_lookup_batch", "_store_batch"):
                        stack.enter_context(patch.object(pub.PublicationWorkspace, method,
                            getattr(namespace["PublicationWorkspace"], method)))
                started, cpu = perf_counter(), process_time()
                with ACTIVE_DIAGNOSTICS.phase("workload"):
                    execute(factory, tier, scenario, evidence, stack, recovery=recovery)
            usage = resource.getrusage(resource.RUSAGE_SELF)
            with engine.connect() as db:
                db_bytes = db.scalar(text("SELECT pg_database_size(current_database())"))
            io = dict(line.split(": ") for line in Path("/proc/self/io").read_text().splitlines())
            evidence["metrics"] = dict(wall_seconds=perf_counter()-started,
                cpu_seconds=process_time()-cpu, peak_rss_bytes=usage.ru_maxrss*1024,
                sql_count=sql["count"], sql_seconds=sql["seconds"], db_bytes=db_bytes,
                io_read_bytes=int(io["read_bytes"]), io_write_bytes=int(io["write_bytes"]))
            evidence["metric_scope"] = (
                "worker/repeat/restart wall; process lifetime RSS/IO; DB retained")
            phases["worker_and_observer_audits"] = perf_counter()-started
            evidence["phase_seconds"] = phases
            evidence["sql"] = sql
            validate_metrics(evidence["metrics"], config(tier)["seconds"])
        finally:
            engine.dispose()
        with ACTIVE_DIAGNOSTICS.phase("result_verification"):
            audit_after = base_audit(admin)
            evidence["base_after"] = audit_after
            compare_outputs(audit_before["counts"], audit_after["counts"])
            require(audit_after["databases"] == sorted([*intent["base_before"]["databases"], name]),
                    "R6_UNEXPECTED_DATABASE_INVENTORY")
            evidence["database_cleanup"] = "PENDING_GROUP_VALIDATION"
            evidence["status"] = "PASS_DIAGNOSTIC_ONLY"
    except BaseException as error:
        evidence["failure_code"] = (str(error) if isinstance(error, LifecycleError)
                                    else "R6_CASE_FAILED")
        raise
    finally:
        admin.dispose()
        evidence["snapshot_artifacts"] = ACTIVE_SNAPSHOTS.artifacts
        write_new(output, evidence)


def main():
    global STAGE, CHILD_DIAGNOSTIC, SNAPSHOT_ROOT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tier", required=True, choices=("S1", "S2", "S3", "S4"))
    parser.add_argument("--admission", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--preflight-only", action="store_true")
    parser.add_argument("--child", choices=("baseline", "r5"), help=argparse.SUPPRESS)
    parser.add_argument("--scenario", choices=SCENARIOS, default="publish", help=argparse.SUPPRESS)
    parser.add_argument("--recover", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.child:
        CHILD_DIAGNOSTIC = (args.output.with_suffix(".bootstrap.json"),
                            dict(tier=args.tier, version=args.child, scenario=args.scenario,
                                 recovery=bool(args.recover)))
    require(args.run != args.preflight_only and not (args.child and args.preflight_only),
            "R6_EXPLICIT_RUN_REQUIRED")
    # Reject host execution BEFORE reading admission, cgroups, settings, env or secrets.
    require(sys.platform == "linux" and Path("/.dockerenv").is_file(), "R6_DOCKER_ONLY")
    STAGE = "admission"
    admission = read_metadata(args.admission)
    root = Path("/workspace")
    preconnection(admission, args.tier, root, platform=sys.platform, container=True,
                  cpu=Path("/sys/fs/cgroup/cpu.max").read_text().strip(),
                  memory=Path("/sys/fs/cgroup/memory.max").read_text().strip())
    require(os.statvfs(root).f_flag & os.ST_RDONLY, "R6_WORKSPACE_WRITABLE")
    require(os.statvfs("/run/secrets").f_flag & os.ST_RDONLY, "R6_SECRET_WRITABLE")
    require(not Path("/run/secrets/pg_password").is_symlink(), "R6_SECRET_LINK")
    require(args.output.parent == Path("/evidence") and not args.output.exists()
            and not args.output.is_symlink(), "R6_NEW_EVIDENCE_REQUIRED")
    SNAPSHOT_ROOT = args.output.parent
    require(os.statvfs("/evidence").f_bavail * os.statvfs("/evidence").f_frsize
            >= 8 * 1024**3, "R6_DISK")
    STAGE = "git_baseline"
    for ref in ("HEAD", "origin/master"):
        actual = subprocess.check_output(
            ["git", "-c", "safe.directory=/workspace", "rev-parse", ref],
            cwd=root, text=True, encoding="utf-8", timeout=10).strip()
        require(actual == HEAD, "R6_GIT_IDENTITY")
    baseline = subprocess.check_output([
        "git", "-c", "safe.directory=/workspace", "show", HEAD+":"+PUBLICATION],
        cwd=root, text=True, encoding="utf-8", timeout=10)
    check_baseline(baseline, (root / PUBLICATION).read_text(encoding="utf-8"))
    if args.preflight_only:
        preflight_only(args.tier, admission, args.output)
        return
    if args.child:
        recovery = read_metadata(args.recover) if args.recover else None
        if recovery is not None:
            require(args.scenario == "interrupt", "R6_RECOVERY_SCENARIO")
            require(args.recover == args.output.with_suffix(".exit.json"), "R6_EXIT_FILE")
            validate_exit(recovery, Path(f'/proc/{recovery["owned_pid"]}').exists())
            validate_snapshot_output(recovery["claim"]["before"], args.output.parent,
                args.output.name, phase_identity(args.output, admission, args.tier,
                    args.child, args.scenario, "initial"))
        run_case(args.tier, args.scenario, args.child, admission, args.output, recovery)
        return
    results = []
    for round_, version in schedule(args.tier):
        for scenario in SCENARIOS if round_ == 1 else ("publish",):
            target = args.output.with_name(args.output.stem+f"_{round_}_{version}_{scenario}.json")
            require(not target.exists(), "R6_EVIDENCE_ALREADY_EXISTS")
            command = [sys.executable, "-B", "-m", __spec__.name, "--run", "--tier", args.tier,
                       "--admission", str(args.admission), "--output", str(target),
                       "--child", version, "--scenario", scenario]
            run_started = perf_counter()
            recovery_command = None
            correlation = dict(tier=args.tier, version=version, scenario=scenario, recovery=False)
            try:
                with subprocess.Popen(command, stdout=subprocess.DEVNULL,
                                      stderr=subprocess.DEVNULL, env=child_environment()) as child:
                    try:
                        code = child.wait(timeout=config(args.tier)["seconds"])
                    except subprocess.TimeoutExpired:
                        child.kill()
                        child.wait(timeout=10)
                        raise
                    owned_pid = child.pid
                if code == 86 and scenario == "interrupt":
                    phase_report = case_phase_report(target, admission, args.tier,
                                                     version, scenario)
                    if not (phase_report["initial"]["classification"] == "PARTIAL"
                            and phase_report["initial"]["last_phase"] in {
                                "publication", "publication_gate"}):
                        write_new(args.output, dict(status="DIAGNOSTIC_INVALID_REVIEW_REQUIRED",
                            phases=phase_report, database_cleanup="CLEANUP_BLOCKED",
                            prior_databases_cleanup="RETAINED_FOR_REVIEW", results=results))
                        raise LifecycleError("R6_PHASE_INCOMPLETE")
                    claim = read_metadata(target.with_suffix(".interrupt.json"))
                    validate_snapshot_output(claim["before"], target.parent, target.name,
                        phase_identity(target, admission, args.tier, version, scenario, "initial"))
                    proof_path = target.with_suffix(".exit.json")
                    write_new(proof_path, dict(claim=claim, exit_code=code, owned_pid=owned_pid))
                    recovery_command = [*command, "--recover", str(proof_path)]
                    remaining = config(args.tier)["seconds"] - (perf_counter()-run_started)
                    if remaining <= 0:
                        raise subprocess.TimeoutExpired(command, config(args.tier)["seconds"])
                    correlation["recovery"] = True
                    recovered = subprocess.run(recovery_command, stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL, timeout=remaining,
                        check=False, env=child_environment())
                    code = recovered.returncode
                    correlation["recovery"] = True
                if code != 0:
                    child_failure = read_child_failure(target.with_suffix(".bootstrap.json"),
                                                       correlation)
                    write_new(args.output, dict(status="CHILD_FAILED_REVIEW_REQUIRED",
                        command=command, exit_code=code, results=results,
                        prior_databases_cleanup="RETAINED_FOR_REVIEW",
                        phases=case_phase_report(target, admission, args.tier, version, scenario),
                        **child_failure,
                        **failed_case_details(target, "R6_CHILD_FAILED")))
                    raise ValueError("R6_CHILD_FAILED")
                if perf_counter()-run_started > config(args.tier)["seconds"]:
                    raise subprocess.TimeoutExpired(command, config(args.tier)["seconds"])
            except subprocess.TimeoutExpired:
                write_new(args.output, dict(status="TIMEOUT_REVIEW_REQUIRED", results=results,
                    prior_databases_cleanup="RETAINED_FOR_REVIEW",
                    phases=case_phase_report(target, admission, args.tier, version, scenario),
                    **failed_case_details(target, "R6_TIMEOUT")))
                raise ValueError("R6_TIMEOUT") from None
            try:
                STAGE = "result_verification"
                value = read_metadata(target)
                validate_snapshot_case(value, target, admission, current=True)
                validate_completed_case(value)
                phase_report = case_phase_report(target, admission, args.tier, version, scenario)
                require_case_phases(phase_report, recovery_command is not None)
                lifecycle_require(value.get("status") == "PASS_DIAGNOSTIC_ONLY"
                                  and value.get("database_cleanup") == "PENDING_GROUP_VALIDATION",
                                  "R6_INCOMPLETE_CASE")
            except (OSError, ValueError, TypeError, AttributeError):
                write_new(args.output, dict(status="INCOMPLETE_CASE_REVIEW_REQUIRED",
                    results=results,
                    phases=case_phase_report(target, admission, args.tier, version, scenario),
                    prior_databases_cleanup="RETAINED_FOR_REVIEW",
                    **failed_case_details(target, "R6_INCOMPLETE_CASE")))
                raise LifecycleError("R6_INCOMPLETE_CASE") from None
            results.append(dict(round=round_, version=version, scenario=scenario,
                                command=command, exit_code=code,
                                recovery_command=recovery_command,
                                phases=phase_report,
                                total_run_wall_seconds=perf_counter()-run_started,
                                artifact=target.name, sha256=hashlib.sha256(metadata_bytes(target))
                                .hexdigest(), metrics=value["metrics"]))
            peer = target.with_name(target.name.replace(
                "_r5_" if version == "r5" else "_baseline_",
                "_baseline_" if version == "r5" else "_r5_"))
            if peer.exists():
                baseline = read_metadata(peer)
                validate_snapshot_case(baseline, peer, admission, current=True)
                try:
                    verify_pair(baseline, value)
                except (ValueError, KeyError, TypeError):
                    write_new(args.output, dict(status="DIVERGENCE_REVIEW_REQUIRED",
                        results=results,
                        artifacts=[peer.name, target.name], database_cleanup="RETAINED_FOR_REVIEW",
                        error_code="R6_PAIR_DIVERGENCE"))
                    raise
    cleanup_identity = phase_identity(args.output, admission, args.tier,
                                      "group", "group", "cleanup")
    cleanup_diagnostics = PhaseDiagnostics(args.output, cleanup_identity, "cleanup")
    try:
        STAGE = "cleanup"
        with cleanup_diagnostics.phase("cleanup"):
            cleanups = cleanup_successful_group(args.output, admission, args.tier, results,
                                                diagnostics=cleanup_diagnostics)
        lifecycle_require(len(cleanups) == len(results)
                          and all(r["database_cleanup"] == "DROPPED_VERIFIED" for r in cleanups),
                          "R6_CLEANUP_NOT_VERIFIED")
        cleanup_phases = read_phases(args.output, cleanup_identity, "cleanup")
        require(cleanup_phases["classification"] == "COMPLETE", "R6_PHASE_INCOMPLETE")
    except Exception as error:
        code = str(error) if isinstance(error, LifecycleError) else "R6_CLEANUP_EXCEPTION"
        write_new(args.output, dict(status="CLEANUP_BLOCKED_REVIEW_REQUIRED", results=results,
                                    phases=read_phases(args.output, cleanup_identity, "cleanup"),
                                    database_cleanup="CLEANUP_BLOCKED", error_code=code))
        raise
    write_new(args.output, dict(status="PAIRED_DIAGNOSTIC_COMPLETE_REVIEW_PENDING", results=results,
                               phases=cleanup_phases,
                               database_cleanup="DROPPED_VERIFIED", cleanups=cleanups,
                               performance_gate="PERFORMANCE_OPEN", next_tier="REVIEW_REQUIRED"))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        if CHILD_DIAGNOSTIC is not None:
            path, correlation = CHILD_DIAGNOSTIC
            try:
                write_new(path, safe_child_failure(STAGE, error, correlation))
            except Exception:
                raise SystemExit(1) from None
        # Fixed classification only, never repr/traceback/connection URL.
        print(json.dumps({"status": "FAILED_CLOSED"}))
        raise SystemExit(1) from None
