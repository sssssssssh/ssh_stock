"""FACTOR-02 only: bounded observation and owned-DB retention, never an authority.

Imports are offline. Business imports and connections occur only inside explicit
entry points, after the independent supervisor lease and physical PG17 checks.
The historical biz03/R6 protocols and R1 V4 source files are not changed.
"""

import argparse
import ctypes
import json
import math
import os
import re
import shutil
import threading
from collections import Counter
from contextlib import contextmanager
from contextvars import ContextVar
from copy import deepcopy
from pathlib import Path
from time import monotonic, process_time, time
from types import SimpleNamespace
from uuid import UUID, uuid4
from weakref import WeakKeyDictionary

from scripts.business_sql_snapshot import RootCounts

BASE = "4f78d02035c55c33bba5f46cbf16a154c1b2ff87"
GIB = 1024**3
FLAGS = ("factor_input_reuse_enabled", "raw_preflight_batch_enabled",
         "factor_cpu_optimization_enabled", "ab_merge_read_enabled",
         "perf_diagnostics_enabled", "worker_diagnostics_enabled")
ARMS = {"baseline": (), "input-reuse": (FLAGS[0],), "raw-preflight": (FLAGS[1],),
        "cpu": (FLAGS[2],), "cpu-input-reuse": (FLAGS[0], FLAGS[2])}
SCALES = {(10, 1): (6650, 13), (50, 1): (33250, 13), (150, 3): (105900, 15)}
scope = ContextVar("factor02_scope", default=("heartbeat_control", "independent_thread"))
STARTUP_STAGES = frozenset({
    "ENTRYPOINT", "ARGUMENTS", "EXECUTION_IDENTITY", "IDENTITY_MOUNT", "ENVIRONMENT",
    "CHECKOUT", "IMAGE_POLICY", "CREDENTIAL_VALIDATION", "LEASE_WAIT", "LEASE_VALIDATION",
    "PG_IDENTITY", "DATABASE_CONNECTION", "DATABASE_SCHEMA", "SYNTHETIC_DATA_PREPARATION",
    "BUSINESS_CONFIGURATION", "MEASUREMENT_SETUP", "ROOT_START", "BUSINESS_DISPATCH",
    "TRANSACTION", "PUBLICATION", "CLEANUP",
})
_startup = ContextVar("factor02_startup_diagnostic", default=None)


def require(value, code):
    if not value:
        raise ValueError(code)


def reset_startup():
    """Diagnostic state only: never an authorization, identity, lease or retry."""
    _startup.set(dict(failure_stage="ENTRYPOINT", last_completed_stage=None, failed=False))


def startup_snapshot():
    value = _startup.get() or {}
    stage = value.get("failure_stage")
    last = value.get("last_completed_stage")
    return dict(failure_stage=stage if stage in STARTUP_STAGES else "ENTRYPOINT",
                last_completed_stage=last if last in STARTUP_STAGES else None)


@contextmanager
def startup_phase(stage):
    require(stage in STARTUP_STAGES, "F02_DIAGNOSTIC_STAGE")
    state = _startup.get()
    if state is None:
        reset_startup()
        state = _startup.get()
    if not state["failed"]:
        state["failure_stage"] = stage
    try:
        yield
    except BaseException:
        state["failed"] = True  # Cleanup cannot replace the first failure boundary.
        raise
    else:
        if not state["failed"]:
            state["last_completed_stage"] = stage


def write_new(path, value):
    """Never replace another attempt, including an incomplete one."""
    path = Path(path)
    require(not path.is_symlink(), "F02_OUTPUT_LINK")
    raw = json.dumps(value, sort_keys=True, indent=2, allow_nan=False).encode()
    require(len(raw) <= 16 * 1024**2, "F02_OUTPUT_BUDGET")
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def executor_failure_details(error):
    """Fixed startup diagnostics; never serialize exception text or frame locals."""
    import sys
    from types import CodeType

    from scripts import business_recalc_measure as driver
    from scripts import factor02_runtime_contract as runtime

    database = sys.modules.get("scripts.v14_test_database")

    classes = {"ValueError", "RuntimeError", "OSError", "ConnectionError", "TimeoutError",
               "FileNotFoundError", "PermissionError", "TypeError", "KeyError",
               "AssertionError", "SystemExit", "KeyboardInterrupt", "JSONDecodeError",
               "UnicodeDecodeError"}
    codes = {"F02_CONFLICTING_MODE", "F02_BUSINESS_BASE", "F02_SCALE", "F02_ARM",
             "F02_RUN_ID", "F02_SUPERVISOR_REQUIRED", "F02_COMPARISON_NOT_AUTHORIZED",
             "F02_ENV_FILE_FORBIDDEN", "F02_IDENTITY_PATH", "F02_IDENTITY_LINK",
             "F02_IDENTITY_FILE", "F02_IDENTITY_REPLACED", "F02_IDENTITY_JSON",
             "F02_IDENTITY_MOUNT", "F02_IDENTITY_WRITABLE_ALIAS", "F02_EXECUTION_IDENTITY",
             "F02_IMAGE_IDENTITY", "F02_IMAGE_POLICY_IDENTITY", "F02_IMAGE_POLICY_HOLD",
             "F02_CHECKOUT_IDENTITY", "F02_CHECKOUT_TIMEOUT", "F02_CHECKOUT_BUDGET",
             "F02_HARNESS_MISMATCH", "F02_DIRTY_CHECKOUT", "F02_BUSINESS_SOURCE",
             "F02_CONTROL_INSTANCE_IDENTITY", "F02_CREDENTIAL_FILE",
             "F02_EVIDENCE_PERMISSIONS", "F02_APP_USER", "F02_TRUSTED_IDENTITY_REQUIRED",
             "F02_SUPERVISOR_LEASE", "F02_SUPERVISOR_STALE", "F02_SUPERVISOR_IDENTITY",
             "F02_HARD_DEADLINE", "F02_CLEAN_COMMITTED_HARNESS_AND_NEW_OUTPUT_REQUIRED",
             "F02_MIGRATION_IDENTITY", "F02_EFFECTIVE_FLAGS_MISMATCH", "F02_FIXTURE_IDENTITY",
             "F02_CLAIM_IDENTITY", "F02_TERMINAL_NOT_SUCCESS", "F02_OUTPUT_IDENTITY",
             "F02_ARGUMENTS", "V14_EXPLICIT_MARKED_PG17_REQUIRED",
             "V14_PHYSICAL_INSTANCE_MARKER_MISMATCH", "V14_PHYSICAL_INSTANCE_ID_MISMATCH"}
    locations = {}
    raisers = {require.__code__, runtime.require.__code__}

    def register(function, module, stage):
        function = getattr(function, "__wrapped__", function)
        code = getattr(function, "__code__", None)
        if (code is None or getattr(function, "__module__", None) != module[:-3].replace("/", ".")
                or Path(code.co_filename).resolve() != Path(__file__).parent.parent/module):
            return
        pending = [code]
        while pending:
            item = pending.pop()
            locations[item] = (module, item.co_name, stage)
            pending.extend(v for v in item.co_consts if isinstance(v, CodeType))

    for namespace, module, functions in (
        (globals(), "scripts/factor02_measurement.py", {
            "configure": "ARGUMENTS", "verify_lease": "LEASE_VALIDATION",
            "wait_for_supervisor": "LEASE_WAIT", "owned_database": "DATABASE_CONNECTION"}),
        (vars(runtime), "scripts/factor02_runtime_contract.py", {
            "validate_identity": "EXECUTION_IDENTITY", "read_identity": "EXECUTION_IDENTITY",
            "_pairs": "EXECUTION_IDENTITY", "verify_identity_mount": "IDENTITY_MOUNT",
            "verify_checkout": "CHECKOUT", "executor_identity": "EXECUTION_IDENTITY",
            "prepare_app_environment": "ENVIRONMENT", "require_policy": "IMAGE_POLICY"}),
    ):
        for name, stage in functions.items():
            register(namespace.get(name), module, stage)
    register(driver.main, "scripts/business_recalc_measure.py", "ENTRYPOINT")
    register(getattr(database, "verified_test_url", None),
             "scripts/v14_test_database.py", "PG_IDENTITY")
    register(Evidence.phase, "scripts/factor02_measurement.py", "MEASUREMENT_SETUP")
    # These exact code objects contain approved direct raises. A callback with
    # the same exception text cannot inherit their trust. CodeType equality also
    # recognizes this same source loaded by python -m as __main__.
    raisers.add(driver.main.__code__)
    raisers.update(c for c, location in locations.items()
                   if location == ("scripts/factor02_runtime_contract.py", "git", "CHECKOUT"))
    raisers.update(c for c, location in locations.items()
                   if location[:2] == ("scripts/business_recalc_measure.py", "argument_error"))
    raisers.update(c for c, location in locations.items()
                   if location[:2] == ("scripts/v14_test_database.py", "verified_test_url"))
    detail = dict(error_class=(type(error).__name__ if type(error).__name__ in classes
                               else "Exception"), error_code="F02_STARTUP_OR_EXECUTOR_FAILURE",
                  failure_stage="UNKNOWN", source_module=None,
                  source_function=None, source_line=None, last_completed_stage=None)
    frame = error.__traceback__
    origin = None
    entrypoint_seen = False
    while frame is not None:
        origin = frame.tb_frame.f_code
        location = locations.get(origin)
        if location is not None:
            module, function, stage = location
            detail.update(source_module=module, source_function=function,
                          source_line=frame.tb_lineno, failure_stage=stage)
            entrypoint_seen |= module == "scripts/business_recalc_measure.py"
        frame = frame.tb_next
    if entrypoint_seen:
        detail.update(startup_snapshot())
    # A matching prefix or even a forged known code from an untrusted caller
    # is insufficient: provenance must be an actual registered safety code object.
    if origin in raisers and detail["source_module"] is not None \
            and type(error) in (ValueError, RuntimeError) \
            and len(error.args) == 1 and type(error.args[0]) is str and error.args[0] in codes:
        detail["error_code"] = error.args[0]
    return detail


def record_executor_failure(argv, error):
    """Also retain pre-connection failures, before main's normal report exists."""
    parser = argparse.ArgumentParser(add_help=False, exit_on_error=False)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--run-id", required=True)
    try:
        args, _ = parser.parse_known_args(argv)
        require(str(UUID(args.run_id)) == args.run_id, "F02_RUN_ID")
        write_new(args.output.with_suffix(".failure.json"), dict(
            schema="factor02.executor-failure.v1", run_id=args.run_id,
            status="FAILED", **executor_failure_details(error), commit="UNCONFIRMED",
            cleanup="RETAINED"))
        return True
    except (Exception, SystemExit):
        return False  # No retries; caller still emits the original safe class.


def parse_cgroup(rows, *, with_current=False):
    current = {}
    if with_current:
        require(rows and rows[0].isdigit(), "F02_CGROUP_CURRENT_UNAVAILABLE")
        current, rows = {"current": int(rows[0])}, rows[1:]
    require(rows and rows[0].isdigit(), "F02_CGROUP_PEAK_UNAVAILABLE")
    metrics = dict(row.split() for row in rows[1:])
    require(all(k in metrics for k in ("usage_usec", "oom", "oom_kill")),
            "F02_CGROUP_METRICS")
    values = {k: int(metrics[k]) for k in ("usage_usec", "oom", "oom_kill")}
    require(min(values.values()) >= 0, "F02_CGROUP_METRICS")
    return dict(current, peak=int(rows[0]), cpu_usec=values["usage_usec"],
                oom=values["oom"] > 0 or values["oom_kill"] > 0)


def executor_terminal_metrics():
    import resource

    rows = []
    for name in ("memory.peak", "cpu.stat", "memory.events"):
        rows.extend((Path("/sys/fs/cgroup")/name).read_text().splitlines())
    return dict(parse_cgroup(rows),
                rss_peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)


def configure(args, environ):
    require(not any((args.optimized, args.biz03_once, args.profile,
                     args.candidate_diagnostics, args.phase_file)), "F02_CONFLICTING_MODE")
    opt_mode = getattr(args, "source_verify_opt", None)
    cpu_mode = getattr(args, "factor_cpu_opt", None)
    reuse_mode = getattr(args, "factor_input_reuse_opt", None)
    lookup_mode = getattr(args, "candidate_lookup_opt", None)
    recalc_mode = getattr(args, "recalc_latency_opt", None)
    if opt_mode is not None:
        require(opt_mode in {"OFF", "ON"}, "F02_EXECUTION_CONFIG")
        require(type(args.implementation_sha) is str
                and re.fullmatch(r"[0-9a-f]{40}", args.implementation_sha) is not None,
                "F02_BUSINESS_BASE")
        expected_env = "true" if opt_mode == "ON" else "false"
        require(environ.get("SOURCE_VERIFY_OPTIMIZATION_ENABLED") == expected_env,
                "F02_EXECUTION_CONFIG")
    else:
        require(
            cpu_mode is None and reuse_mode is None and lookup_mode is None
            and recalc_mode is None,
            "F02_EXECUTION_CONFIG",
        )
        require(args.implementation_sha == BASE, "F02_BUSINESS_BASE")
    require((args.stocks, args.months) in SCALES, "F02_SCALE")
    require(args.arm in ARMS, "F02_ARM")
    require(args.run_id and str(UUID(args.run_id)) == args.run_id, "F02_RUN_ID")
    require(args.supervisor_lease is not None, "F02_SUPERVISOR_REQUIRED")
    if recalc_mode is not None:
        require(
            recalc_mode in {"OFF", "ON"} and opt_mode == "ON" and cpu_mode == "ON"
            and reuse_mode == "OFF" and lookup_mode == "OFF",
            "F02_EXECUTION_CONFIG",
        )
        require(args.arm == "cpu", "F02_EXECUTION_CONFIG")
        require(environ.get("FACTOR_CPU_OPTIMIZATION_ENABLED") == "true", "F02_EXECUTION_CONFIG")
        require(environ.get("FACTOR_INPUT_REUSE_ENABLED") == "false", "F02_EXECUTION_CONFIG")
        require(
            environ.get("PUBLICATION_CANDIDATE_LOOKUP_OPTIMIZATION_ENABLED") == "false",
            "F02_EXECUTION_CONFIG",
        )
        expected_recalc_env = "true" if recalc_mode == "ON" else "false"
        require(
            environ.get("RECALCULATION_LATENCY_OPTIMIZATION_ENABLED") == expected_recalc_env,
            "F02_EXECUTION_CONFIG",
        )
    elif lookup_mode is not None:
        require(lookup_mode in {"OFF", "ON"} and opt_mode == "ON"
                and cpu_mode == "ON" and reuse_mode == "OFF",
                "F02_EXECUTION_CONFIG")
        require(args.arm == "cpu", "F02_EXECUTION_CONFIG")
        require(environ.get("FACTOR_CPU_OPTIMIZATION_ENABLED") == "true", "F02_EXECUTION_CONFIG")
        require(environ.get("FACTOR_INPUT_REUSE_ENABLED") == "false", "F02_EXECUTION_CONFIG")
        expected_lookup_env = "true" if lookup_mode == "ON" else "false"
        require(
            environ.get("PUBLICATION_CANDIDATE_LOOKUP_OPTIMIZATION_ENABLED")
            == expected_lookup_env,
            "F02_EXECUTION_CONFIG",
        )
    elif reuse_mode is not None:
        require(reuse_mode in {"OFF", "ON"} and opt_mode == "ON" and cpu_mode == "ON",
                "F02_EXECUTION_CONFIG")
        expected_arm = "cpu-input-reuse" if reuse_mode == "ON" else "cpu"
        require(args.arm == expected_arm, "F02_EXECUTION_CONFIG")
        require(environ.get("FACTOR_CPU_OPTIMIZATION_ENABLED") == "true", "F02_EXECUTION_CONFIG")
        expected_reuse_env = "true" if reuse_mode == "ON" else "false"
        require(environ.get("FACTOR_INPUT_REUSE_ENABLED") == expected_reuse_env,
                "F02_EXECUTION_CONFIG")
    elif cpu_mode is not None:
        require(cpu_mode in {"OFF", "ON"} and opt_mode == "ON", "F02_EXECUTION_CONFIG")
        expected_arm = "cpu" if cpu_mode == "ON" else "baseline"
        require(args.arm == expected_arm, "F02_EXECUTION_CONFIG")
        expected_cpu_env = "true" if cpu_mode == "ON" else "false"
        require(environ.get("FACTOR_CPU_OPTIMIZATION_ENABLED") == expected_cpu_env,
                "F02_EXECUTION_CONFIG")
    else:
        # Explicit single-arm interfaces exist, but non-compare modes permit baseline only.
        require(args.arm == "baseline", "F02_COMPARISON_NOT_AUTHORIZED")
    flags = {key: key in ARMS[args.arm] for key in FLAGS}
    for key, value in flags.items():
        environ[key.upper()] = str(value).lower()
    return flags


def verify_lease(path, run_id, *, expected, now=time):
    from scripts.factor02_runtime_contract import BINDINGS, TrustedIdentity, finite

    require(isinstance(expected, TrustedIdentity), "F02_TRUSTED_IDENTITY_REQUIRED")
    identity = expected.values()
    path = Path(path)
    require(not path.is_symlink() and path.is_file() and path.stat().st_size <= 65536,
            "F02_SUPERVISOR_LEASE")
    value = json.loads(path.read_text(encoding="utf-8"))
    instant = now()
    require(finite(instant) and value.get("run_id") == run_id == identity["run_id"]
            and value.get("state") == "ADMITTED" and finite(value.get("observed_epoch"))
            and 0 <= instant - value["observed_epoch"] <= 10,
            "F02_SUPERVISOR_STALE")
    require(all(value.get(key) == identity[key] for key in set(BINDINGS) | set(identity)),
            "F02_SUPERVISOR_IDENTITY")
    require(finite(value.get("hard_deadline_epoch"))
            and 0 < value["hard_deadline_epoch"]-instant <= 4500, "F02_HARD_DEADLINE")
    return value


def wait_for_supervisor(path, run_id, *, expected):
    import time as timing

    with startup_phase("LEASE_WAIT"):
        deadline = monotonic()+10
        while not Path(path).exists() and monotonic() < deadline:
            timing.sleep(.2)
    with startup_phase("LEASE_VALIDATION"):
        return verify_lease(path, run_id, expected=expected)


def sql_kind(statement, context, stage):
    """Use compiled DML type; only the pinned lookup CTE has a trusted identity."""
    compiled = getattr(context, "compiled", None)
    node = getattr(compiled, "statement", None)
    for attribute, label in (("is_select", "SELECT"), ("is_insert", "INSERT"),
                             ("is_update", "UPDATE"), ("is_delete", "DELETE")):
        if getattr(node, attribute, False) is True:
            return label
    words = statement.lstrip().split(None, 1)
    token = words[0].upper() if words else ""
    if token == "WITH":
        if stage == "candidate.lookup" and statement.lstrip().startswith("WITH input_keys AS ("):
            return "SELECT"  # Exact business source checked against BASE before execution.
        return "OTHER"       # WITH INSERT/DELETE is never guessed to be a SELECT.
    if token in {"SELECT", "INSERT", "UPDATE", "DELETE", "LOCK"}:
        return token
    if token in {"SET", "SHOW", "BEGIN", "COMMIT", "ROLLBACK", "SAVEPOINT", "RELEASE"}:
        return "CONTROL"
    return "OTHER"


@contextmanager
def area(domain, stage):
    token = scope.set((domain, stage))
    try:
        yield
    finally:
        scope.reset(token)


class Evidence:
    def __init__(self, *, clock=monotonic):
        self.clock = clock
        self.main_thread = threading.get_ident()
        self.lock = threading.RLock()
        self.calls, self.sql, self.fetches = [], {}, {}
        self.all_sql = {}
        self.statement_tables = WeakKeyDictionary()
        self.visibility_checks = []
        self.counts = RootCounts()
        self.root_started = self.root_ended = self.cpu_started = None
        self.root_snapshot = None
        self.pending = 0
        self.root_active = False
        self.cleanup_started = None
        self.patch_rows = Counter()
        self.patch_batches = Counter()
        self.delivered_rows = Counter()
        self.publish_commit_pending = False
        self.materialize_started = ContextVar("f02_materialize", default=None)
        self.root_id = None
        self.watch_stop = threading.Event()
        self.watch_thread = None
        self.cancel_thread = None

    def watch_supervisor(self, factory, args):
        """A lost host monitor cannot leave an unsupervised load running forever."""
        self.watch_factory = factory
        if self.watch_thread is not None:
            return
        lease = verify_lease(args.supervisor_lease, args.run_id, expected=args.execution_expected)
        require(type(lease.get("hard_deadline_epoch")) in (int, float)
                and math.isfinite(lease["hard_deadline_epoch"])
                and 0 < lease["hard_deadline_epoch"]-time() <= 4500, "F02_HARD_DEADLINE")

        def watch():
            lost_at = None
            while not self.watch_stop.wait(1):
                try:
                    verify_lease(args.supervisor_lease, args.run_id,
                                 expected=args.execution_expected)
                except Exception:
                    if lost_at is None:
                        lost_at = time()
                        if self.root_id is not None and self.watch_factory is not None:
                            def request_cancel():
                                try:
                                    from app.api.v1.jobs import cancel_job

                                    with area("task_control", "supervisor_lost_cancel"):
                                        with self.watch_factory() as db:
                                            cancel_job(UUID(self.root_id), db=db)
                                except Exception:
                                    pass  # Retain; the watchdog must not block on DB I/O.

                            self.cancel_thread = threading.Thread(target=request_cancel,
                                name="factor02-cancel", daemon=True)
                            self.cancel_thread.start()
                if time() >= min(lease["hard_deadline_epoch"]-1,
                                  lost_at+10 if lost_at is not None else float("inf")):
                    # Only this explicitly isolated App process. This is FAILED /
                    # UNCONFIRMED, never a business CANCELLED or cleanup permission.
                    os._exit(86)

        self.watch_thread = threading.Thread(target=watch, name="factor02-lease", daemon=True)
        self.watch_thread.start()

    def interval(self, domain, stage, began, ended, *, failed=False):
        with self.lock:
            require(len(self.calls) < 30000, "F02_INTERVAL_BUDGET")
            self.calls.append(dict(domain=domain, stage=stage, start=began, end=ended,
                                   seconds=ended-began, failed=failed, inclusive=True))

    def root_boundary(self, args, db=None):
        """Synchronous check at the real enqueue/claim/dispatch boundaries.

        A read cannot eliminate every concurrent revocation race. The immutable
        binding and existing watchdog continue throughout execution. A committed
        root is retained and cancellation requested through the original API.
        """
        try:
            verify_lease(args.supervisor_lease, args.run_id, expected=args.execution_expected)
        except Exception:
            if self.root_id is not None and db is not None:
                cancellation = "UNCONFIRMED"
                try:
                    from app.api.v1.jobs import cancel_job

                    db.rollback()
                    cancel_job(UUID(self.root_id), db=db)
                    cancellation = "REQUEST_ACKNOWLEDGED"
                except Exception:
                    pass  # The original lease failure is still raised; retain DB.
                try:
                    write_new(args.output.with_suffix(".lease-loss.json"), dict(
                        run_id=args.run_id, root_job_id=self.root_id, status="FAILED",
                        cleanup="RETAINED", cancellation=cancellation,
                        error_code="F02_PRE_DISPATCH_LEASE_LOST"))
                except Exception:
                    pass  # No retry or success when evidence storage also fails.
            raise

    @contextmanager
    def root_session(self, args, factory):
        self.root_boundary(args)  # Before opening the root's database session.
        with factory() as db:
            yield db

    @contextmanager
    def phase(self, domain, stage):
        began, failed = self.clock(), False
        boundary = {("initialization", "seed"): "SYNTHETIC_DATA_PREPARATION",
                    ("verification", "input_snapshot"): "SYNTHETIC_DATA_PREPARATION",
                    ("task_control", "enqueue"): "BUSINESS_DISPATCH",
                    ("task_control", "claim"): "BUSINESS_DISPATCH",
                    ("business", "worker.execute"): "BUSINESS_DISPATCH"}.get((domain, stage))
        from contextlib import nullcontext

        with area(domain, stage), (startup_phase(boundary) if boundary else nullcontext()):
            try:
                yield
            except BaseException:
                failed = True
                raise
            finally:
                self.interval(domain, stage, began, self.clock(), failed=failed)

    def begin_root(self):
        require(self.root_started is None and self.pending == 0, "F02_ROOT_ALREADY_STARTED")
        self.root_started, self.cpu_started = self.clock(), process_time()
        self.root_active = True

    def freeze_root(self):
        with self.lock:
            require(self.root_active and self.pending == 0, "F02_SQL_IN_FLIGHT")
            self.root_ended = self.clock()
            self.root_active = False
            frozen = self.counts.freeze()
            self.root_snapshot = dict(
                schema="factor02.root.v1", started=self.root_started, ended=self.root_ended,
                wall_seconds=self.root_ended-self.root_started,
                process_cpu_seconds=process_time()-self.cpu_started,
                sql_attempts=frozen, sql=deepcopy(self.sql), fetches=deepcopy(self.fetches),
                intervals=deepcopy([v for v in self.calls
                                   if v["start"] >= self.root_started]),
                patch_rows=dict(self.patch_rows),
                patch_batches=dict(self.patch_batches),
                delivered_rows=dict(self.delivered_rows),
                rr_no_candidate_leak=(bool(self.visibility_checks)
                                      and all(self.visibility_checks)),
                worker_finally_seconds=(self.root_ended-self.cleanup_started
                                        if self.cleanup_started is not None else None),
                server_execution_seconds="NOT_MEASURED", wire_bytes="NOT_MEASURED")
            return deepcopy(self.root_snapshot)

    def before(self, conn, cursor, statement, parameters, context, many):
        domain, stage = scope.get()
        if threading.get_ident() == self.main_thread and domain == "heartbeat_control":
            domain, stage = ("task_control", "orchestration") if self.root_active \
                else ("verification", "independent_verification")
        # Job control is counted separately even when invoked from a business span.
        compiled = getattr(context, "compiled", None)
        node = getattr(compiled, "statement", None)
        table = getattr(getattr(node, "table", None), "name", None)
        if getattr(node, "is_select", False) and hasattr(node, "get_final_froms"):
            try:
                with self.lock:
                    table = self.statement_tables[compiled]
            except (KeyError, TypeError):
                # get_final_froms repeats ORM construction. Resolve once per
                # compiled shape; never cache executions, parameters or results.
                tables = node.get_final_froms()
                table = getattr(tables[0], "name", None) if len(tables) == 1 else None
                try:
                    with self.lock:
                        self.statement_tables[compiled] = table
                except TypeError:
                    pass  # Uncacheable test/custom compilers retain exact attribution.
        if table == "job_run" and domain == "business":
            domain = "task_control"
        kind = sql_kind(statement, context, stage)
        with self.lock:
            counted = self.root_active and self.counts.begin(kind)
            context.factor02_attempt = (self.clock(), domain, stage, kind, counted)
            metric = self.all_sql.setdefault((domain, stage, kind), Counter())
            metric["attempts"] += 1
            if counted:
                self.pending += 1
                key = (domain, stage, kind)
                metric = self.sql.setdefault(key, Counter())
                metric["attempts"] += 1

    def end(self, context, *, failed=False):
        with self.lock:
            value = getattr(context, "factor02_attempt", None)
            if value is None:
                return
            context.factor02_attempt = None
            began, domain, stage, kind, counted = value
            total = self.all_sql[domain, stage, kind]
            total["execute_wall_seconds"] += self.clock()-began
            total["failures"] += int(failed)
            if counted:
                metric = self.sql[domain, stage, kind]
                metric["execute_wall_seconds"] += self.clock()-began
                metric["failures"] += int(failed)
                self.pending -= 1
                self.counts.end()

    def after(self, conn, cursor, statement, parameters, context, many):
        self.end(context)

    def failed(self, error):
        self.end(error.execution_context, failed=True)

    def serializable_root(self):
        value = deepcopy(self.root_snapshot)
        if value is None:
            return None
        value["sql"] = [dict(domain=k[0], stage=k[1], kind=k[2], **dict(v))
                        for k, v in value["sql"].items()]
        value["fetches"] = [dict(domain=k[0], stage=k[1], operation=k[2], **dict(v))
                            for k, v in value["fetches"].items()]
        value["top_level_intervals"] = [dict(v, inclusive=False)
            for v in value["intervals"] if v["stage"] in {"enqueue", "claim", "worker.execute"}]
        value["top_level_unattributed_seconds"] = value["wall_seconds"]-sum(
            v["seconds"] for v in value["top_level_intervals"])
        value["timing_semantics"] = (
            "top_level_intervals are disjoint; all other intervals are inclusive; "
            "execute wall, fetch, delivered_rows and DataFrame timings must not be summed")
        return value

    def install(self, patch, engine):
        """Wrap actual calls, never replace business calculation or SQL."""
        import psycopg
        from app.repositories import calculation_frame
        from app.services import calculation_progress, data_publication, job_worker, recalculation
        from app.services.factors import service as factors
        from app.services.market import service as market
        from app.services.opportunity import service as opportunity
        from app.services.sector import service as sector
        from app.services.theme import service as theme
        from app.services.trade_status import service as status
        from app.services.trend import service as trend
        from sqlalchemy import event
        from sqlalchemy.orm import Session

        self.engine, self.listeners = engine, []
        for name, handler in (("before_cursor_execute", self.before),
                              ("after_cursor_execute", self.after), ("handle_error", self.failed)):
            self.listeners.append((name, handler))
            event.listen(engine, name, handler)

        def wrap(owner, name, stage, *, materialize=False):
            original = getattr(owner, name)

            def measured(*args, **kwargs):
                if stage == "market.total":
                    from sqlalchemy import text

                    with self.phase("observation", "rr_visibility"):
                        with engine.connect().execution_options(
                                isolation_level="REPEATABLE READ") as reader:
                            reader.execute(text("SET TRANSACTION READ ONLY"))
                            self.visibility_checks.append(reader.scalar(text(
                                "SELECT count(*) FROM public.stock_factor_daily")) == 0)
                if stage == "worker.cleanup" and self.cleanup_started is None:
                    self.cleanup_started = self.clock()
                parent = scope.get()[0]
                domain = "heartbeat_control" if threading.get_ident() != self.main_thread \
                    else parent if not self.root_active or parent == "observation" else "business"
                actual_stage = stage
                if stage == "transaction.commit" and self.publish_commit_pending \
                        and threading.get_ident() == self.main_thread:
                    actual_stage = "publication.commit"
                    self.publish_commit_pending = False
                with self.phase(domain, actual_stage):
                    result = original(*args, **kwargs)
                if stage == "publication.total" and args[2] == "SUCCESS" \
                        and str(args[1].id) == self.root_id:
                    self.publish_commit_pending = True
                if materialize:
                    self.materialize_started.set(self.clock())
                if stage == "candidate.store":
                    with self.lock:
                        for row in args[1]:
                            self.patch_rows[row["table_name"]] += 1
                        self.patch_batches[args[1][0]["table_name"]] += 1
                return result

            patch.setattr(owner, name, measured)

        wrap(recalculation, "validate_recalculation_raw_prerequisites", "raw.preflight")
        for module, cls, label in ((status, status.TradeStatusService, "trade_status"),
                                   (factors, factors.FactorService, "factor"),
                                   (market, market.MarketService, "market"),
                                   (sector, sector.SectorService, "sector"),
                                   (theme, theme.ThemeFactorService, "theme"),
                                   (trend, trend.TrendService, "trend"),
                                   (opportunity, opportunity.OpportunityService, "opportunity")):
            wrap(cls, "recalc", label+".total")
            # Imported aliases must be wrapped where the service actually uses them.
            original_compute = module.run_calculation
            original_replace = module.replace_slice_rows

            def compute(method):
                def measured(name, *args, **kwargs):
                    with self.phase("business", "engine."+name):
                        result = method(name, *args, **kwargs)
                    self.materialize_started.set(self.clock())
                    return result
                return measured

            def replace(method):
                def measured(*args, **kwargs):
                    began = self.materialize_started.get()
                    self.materialize_started.set(None)
                    if began is not None:
                        self.interval("business", "result.materialize", began, self.clock())
                    return method(*args, **kwargs)
                return measured

            patch.setattr(module, "run_calculation", compute(original_compute))
            patch.setattr(module, "replace_slice_rows", replace(original_replace))
        wrap(recalculation, "validate_cross_table_range", "quality.cross_table")
        wrap(data_publication, "finish_publication", "publication.total")
        wrap(data_publication.PublicationWorkspace, "_lookup_batch", "candidate.lookup")
        wrap(data_publication.PublicationWorkspace, "_store_batch", "candidate.store")
        wrap(data_publication.PublicationWorkspace, "close", "worker.cleanup")
        wrap(Session, "commit", "transaction.commit")
        # DataFrame factory proxy is local to the reader module, not global pandas.
        pandas = calculation_frame.pd

        def frame(*args, **kwargs):
            with self.phase("business", "dataframe.construct"):
                return pandas.DataFrame(*args, **kwargs)

        patch.setattr(calculation_frame, "pd", SimpleNamespace(DataFrame=frame))
        progress_report = calculation_progress.ProgressStep.report

        def progress(step, phase, **kwargs):
            began = getattr(step, "factor02_prepare", None)
            if began is not None and phase != "prepare":
                self.interval("business", "candidate.prepare", began, self.clock())
                step.factor02_prepare = None
            if step.kind == "candidate" and phase == "prepare":
                step.factor02_prepare = self.clock()
            if step.kind == "read" and phase == "complete":
                self.delivered_rows[step.name] += kwargs.get("completed_rows", 0)
                self.interval("business", "read."+step.name, step.started, self.clock())
            if step.kind == "validate" and step.name == "factors.input_verify" \
                    and phase == "complete":
                self.interval("business", "validate."+step.name, step.started, self.clock())
            return progress_report(step, phase, **kwargs)

        patch.setattr(calculation_progress.ProgressStep, "report", progress)
        original_join = threading.Thread.join

        def join(thread, *args, **kwargs):
            if thread.name.startswith("job-heartbeat-"):
                self.cleanup_started = self.cleanup_started or self.clock()
            return original_join(thread, *args, **kwargs)

        patch.setattr(threading.Thread, "join", join)
        for cursor in (psycopg.Cursor, psycopg.ServerCursor):
            for name in ("fetchone", "fetchmany", "fetchall"):
                original = getattr(cursor, name)

                def fetching(method, operation):
                    def measured(*args, **kwargs):
                        began, failed, result = self.clock(), True, None
                        try:
                            result = method(*args, **kwargs)
                            failed = False
                            return result
                        finally:
                            with self.lock:
                                if self.root_active:
                                    key = (*scope.get(), operation)
                                    metric = self.fetches.setdefault(key, Counter())
                                    metric["calls"] += 1
                                    metric["wall_seconds"] += self.clock()-began
                                    metric["failed_calls"] += int(failed)
                                    if not failed:
                                        metric["known_rows"] += (int(result is not None)
                                                                  if operation == "fetchone"
                                                                  else len(result))
                    return measured

                patch.setattr(cursor, name, fetching(original, name))

        # A Provider call is a measurement error, even if configuration would allow it.
        def no_provider(*args, **kwargs):
            raise RuntimeError("F02_PROVIDER_FORBIDDEN")

        patch.setattr(job_worker, "_provider", no_provider)

    def close(self):
        from sqlalchemy import event

        self.watch_stop.set()
        if self.watch_thread is not None:
            self.watch_thread.join(timeout=2)
            require(not self.watch_thread.is_alive(), "F02_WATCHER_EXIT_UNCONFIRMED")
        if self.cancel_thread is not None:
            self.cancel_thread.join(timeout=2)
            require(not self.cancel_thread.is_alive(), "F02_CANCEL_EXIT_UNCONFIRMED")
        for name, handler in reversed(getattr(self, "listeners", [])):
            event.remove(self.engine, name, handler)


@contextmanager
def owned_database(patch, args, state):
    """No DROP in this process, on success or failure. Supervisor owns cleanup."""
    from scripts.v14_test_database import verified_test_url

    prepare_started = monotonic()
    lease = verify_lease(args.supervisor_lease, args.run_id, expected=args.execution_expected)
    require(lease["harness_sha"] == state["harness_sha"], "F02_HARNESS_MISMATCH")
    with startup_phase("PG_IDENTITY"):
        url = verified_test_url()  # Must precede CREATE, Settings and Alembic imports.
    from alembic import command
    from alembic.config import Config
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker

    name = "f02_"+uuid4().hex+"_test"
    state.update(database=name, run_id=args.run_id, cleanup="RETAINED_FOR_SUPERVISOR",
                 app_id=lease["app_id"], pg_id=lease["pg_id"],
                 app_image=lease.get("app_image", "NOT_MEASURED"),
                 pg_image=lease.get("pg_image", "NOT_MEASURED"),
                 marker=os.environ["V14_TEST_INSTANCE"],
                 system_identifier=os.environ["V14_TEST_SYSTEM_IDENTIFIER"])
    write_new(args.output.with_suffix(".db-intent.json"), state)
    admin = create_engine(url, isolation_level="AUTOCOMMIT", hide_parameters=True)
    engine = None
    try:
        verify_lease(args.supervisor_lease, args.run_id, expected=args.execution_expected)
        with startup_phase("DATABASE_CONNECTION"):
            with admin.connect() as db:
                # If the CREATE response is lost, intent remains; never retry/drop.
                db.execute(text(f'CREATE DATABASE "{name}"'))
                identity = db.execute(text("SELECT d.oid, r.rolname AS owner FROM pg_database d "
                    "JOIN pg_roles r ON r.oid=d.datdba WHERE d.datname=:name"),
                    {"name": name}).mappings().one()
                state.update(oid=identity["oid"], owner=identity["owner"])
                state["postgres_version"] = db.scalar(text("SHOW server_version"))
        write_new(args.output.with_suffix(".db-created.json"), state)
        state["database_create_and_verify_seconds"] = monotonic()-prepare_started
        engine = create_engine(url.set(database=name), hide_parameters=True)
        migration_started = monotonic()
        with startup_phase("DATABASE_SCHEMA"):
            with engine.begin() as db:
                config = Config("alembic.ini")
                config.attributes["connection"] = db
                command.upgrade(config, "head")
                current = db.scalar(text("SELECT version_num FROM alembic_version"))
                from alembic.script import ScriptDirectory

                require(ScriptDirectory.from_config(config).get_heads() == [current]
                        == ["0058_data_publication"], "F02_MIGRATION_IDENTITY")
                state["alembic_current"] = state["alembic_heads"] = current
        state["migration_seconds"] = monotonic()-migration_started
        state["admin_and_migration_sql"] = "NOT_MEASURED"
        factory = sessionmaker(bind=engine, expire_on_commit=False)
        patch.setattr("app.core.agent_db.SessionLocal", factory)
        yield factory, engine
    finally:
        with startup_phase("CLEANUP"):
            if engine is not None:
                engine.dispose()
            admin.dispose()


def cleanup_permitted(intent, result, execution, database):
    """Independent facts required jointly; a child exit/empty sessions alone is insufficient."""
    require(re.fullmatch(r"f02_[0-9a-f]{32}_test", intent.get("database", "")),
            "F02_DATABASE_NAME")
    require(database == {"name": intent["database"], "oid": intent.get("oid"),
                         "owner": intent.get("owner"), "marker": intent["marker"],
                         "system_identifier": intent["system_identifier"],
                         "sessions": 0, "prepared_transactions": 0,
                         "job_status": "SUCCESS", "publication": "PUBLISHED"},
            "F02_DATABASE_FACTS")
    require(result.get("run_id") == intent["run_id"]
            and result.get("status") == "COMPLETE"
            and result.get("commit") == "CONFIRMED", "F02_COMMIT_UNCONFIRMED")
    require(execution == {"app_id": result.get("app_id"), "run_id": intent["run_id"],
                          "container_exited": True, "exit_code": 0,
                          "private_pid_namespace": True, "no_escape_mounts": True,
                          "runtime_scope_closed": True, "supervisor_healthy": True},
            "F02_EXECUTOR_UNCONFIRMED")
    require(re.fullmatch(r"[0-9a-f]{64}", execution["app_id"] or ""), "F02_APP_ID")


def allocated_bytes(path):
    """Windows allocated size, not st_size. Unknown/error is never zero."""
    require(os.name == "nt", "F02_ALLOCATED_SIZE_UNAVAILABLE")
    function = ctypes.windll.kernel32.GetCompressedFileSizeW
    function.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_ulong)]
    function.restype = ctypes.c_ulong
    high = ctypes.c_ulong()
    ctypes.windll.kernel32.SetLastError(0)
    low = function(str(Path(path).resolve()), ctypes.byref(high))
    require(low != 0xFFFFFFFF or ctypes.windll.kernel32.GetLastError() == 0,
            "F02_ALLOCATED_SIZE_FAILED")
    return (high.value << 32) | low


class ResourceGuard:
    """Only FACTOR-02 budgets; no R6 admission, generic runner or permission issuance."""
    def __init__(self, scale, initial, *, wave_started, arm_started, wave_growth_start):
        require(scale in ("Smoke", "Small", "Medium"), "F02_SCALE")
        index = ("Smoke", "Small", "Medium").index(scale)
        self.db_limit = (GIB//2, GIB, 2*GIB)[index]
        self.growth_limit = (GIB, 2*GIB, 4*GIB)[index]
        self.free_start = (20*GIB, 30*GIB, 40*GIB)[index]
        self.free_stop = (10*GIB, 15*GIB, 20*GIB)[index]
        self.root_limit = (900, 1800, 3600)[index]
        self.arm_limit = (1800, 2700, 4500)[index]
        self.initial = deepcopy(initial)
        self.wave_started, self.arm_started = wave_started, arm_started
        self.wave_growth_start = wave_growth_start
        self.wave_limit = 7200 if wave_growth_start.get("execution_mode") == "smoke" else 28800
        self.wave_growth_limit = 4*GIB if self.wave_limit == 7200 else 8*GIB
        self.evidence_limit = 128*1024**2 if self.wave_limit == 7200 else 256*1024**2
        require(wave_growth_start.get("identity") == initial["identity"],
                "F02_WAVE_VHDX_IDENTITY")
        self.app_high_samples = 0
        self.last_heartbeat = None

    def check(self, sample, *, now, preflight=False, stopping=False):
        mandatory = ("sampled", "host_free", "host_ram_free", "docker_ram", "docker_cpus",
                     "logical", "allocated", "identity", "app_bytes", "app_rss", "pg_bytes",
                     "app_oom", "pg_oom", "pg_fs_free", "evidence_free", "fallback_free",
                     "runner_alive", "supervisor_alive", "db_bytes", "evidence_bytes",
                     "app_memory_peak", "pg_memory_peak", "app_cpu_usec", "pg_cpu_usec")
        db_pending = (not preflight
                      and sample.get("db_creation_state") == "CREATION_PENDING"
                      and sample.get("db_bytes") == "NOT_YET_AVAILABLE")
        require(all(k in sample and sample[k] is not None for k in mandatory),
                "F02_RESOURCE_NOT_MEASURED")
        require(not (sample.get("db_creation_state") == "CREATION_PENDING"
                     and sample.get("db_bytes") != "NOT_YET_AVAILABLE"),
                "F02_RESOURCE_INVALID")
        require(all(type(sample[k]) in (int, float) and math.isfinite(sample[k])
                    and sample[k] >= 0 for k in mandatory if k not in {
                        "identity", "app_oom", "pg_oom", "runner_alive", "supervisor_alive"}
                    and not (db_pending and k == "db_bytes")),
                "F02_RESOURCE_INVALID")
        require(0 <= now-sample["sampled"] <= 10, "F02_SAMPLE_STALE")
        require(min(sample[k] for k in ("app_memory_peak", "pg_memory_peak", "app_rss",
                                        "app_bytes", "pg_bytes")) > 0,
                "F02_RESOURCE_NOT_MEASURED")
        require(sample["identity"] == self.initial["identity"], "F02_VHDX_IDENTITY")
        require(sample["supervisor_alive"] is True, "F02_SUPERVISOR_LOST")
        require(sample["runner_alive"] is True, "F02_RUNNER_LOST")
        require(now-self.wave_started < self.wave_limit and now-self.arm_started < self.arm_limit,
                "F02_DEADLINE")
        require(stopping or sample.get("cancel_requested", False) is False, "F02_USER_CANCEL")
        require(sample.get("output_writable", True) is True, "F02_OUTPUT_FAILED")
        require(not sample["app_oom"] and not sample["pg_oom"], "F02_OOM")
        require(sample["host_free"] >= (self.free_start if preflight else self.free_stop),
                "F02_HOST_DISK")
        require(sample["host_ram_free"] >= (10*GIB if preflight else 2*GIB), "F02_HOST_RAM")
        require(sample["docker_ram"] >= 9*GIB and sample["docker_cpus"] >= 4,
                "F02_DOCKER_RESOURCES")
        require(min(sample["pg_fs_free"], sample["evidence_free"]) >= 8*GIB
                and sample["fallback_free"] >= GIB, "F02_FILESYSTEM_SPACE")
        for field in ("logical", "allocated"):
            require(0 <= sample[field]-self.initial[field] < self.growth_limit,
                    "F02_ARM_DISK_GROWTH")
            require(0 <= sample[field]-self.wave_growth_start[field] < self.wave_growth_limit,
                    "F02_WAVE_DISK_GROWTH")
        if not db_pending:
            require(sample["db_bytes"] < self.db_limit, "F02_DATABASE_GROWTH")
        require(sample["evidence_bytes"] < self.evidence_limit, "F02_EVIDENCE_BUDGET")
        self.app_high_samples = self.app_high_samples+1 if sample["app_bytes"] >= .9*4*GIB else 0
        require(sample["app_rss"] < 2.75*GIB and self.app_high_samples < 2,
                "F02_APP_MEMORY")
        require(sample["pg_bytes"] < .9*3*GIB, "F02_PG_MEMORY")
        if sample.get("root_started") is not None and not stopping:
            require(now-sample["root_started"] < self.root_limit, "F02_ROOT_TIMEOUT")
        if sample.get("job_running") is True:
            heartbeat = sample.get("heartbeat_epoch")
            require(type(heartbeat) in (float, int) and 0 <= time()-heartbeat < 90,
                    "F02_HEARTBEAT_STALE")

    def check_terminal(self, host, app, pg, db_bytes, root_seconds, *, now):
        """Fresh exit proof closes the final sampling gap; no fake running sample."""
        numeric = [db_bytes, root_seconds, app["rss_peak"], app["peak"], app["cpu_usec"],
                   pg["peak"], pg["cpu_usec"], *[host[k] for k in (
                       "host_free", "host_ram_free", "evidence_free", "fallback_free",
                       "logical", "allocated")]]
        require(all(type(v) in (int, float) and math.isfinite(v) and v >= 0 for v in numeric),
                "F02_TERMINAL_METRICS_UNKNOWN")
        require(all(type(v.get("oom")) is bool for v in (app, pg))
                and min(app["rss_peak"], app["peak"], pg["peak"], db_bytes) > 0,
                "F02_TERMINAL_METRICS_UNKNOWN")
        require(root_seconds < self.root_limit, "F02_ROOT_TIMEOUT")
        require(now < min(self.wave_started+self.wave_limit, self.arm_started+self.arm_limit),
                "F02_DEADLINE")
        require(host["identity"] == self.initial["identity"], "F02_VHDX_IDENTITY")
        for key in ("logical", "allocated"):
            require(0 <= host[key]-self.initial[key] < self.growth_limit,
                    "F02_ARM_DISK_GROWTH")
            require(0 <= host[key]-self.wave_growth_start[key] < self.wave_growth_limit,
                    "F02_WAVE_DISK_GROWTH")
        require(host["host_free"] >= self.free_stop, "F02_HOST_DISK")
        require(host["host_ram_free"] >= 2*GIB, "F02_HOST_RAM")
        require(host["docker_ram"] >= 9*GIB and host["docker_cpus"] >= 4,
                "F02_DOCKER_RESOURCES")
        require(host["evidence_free"] >= 8*GIB and host["fallback_free"] >= GIB,
                "F02_FILESYSTEM_SPACE")
        require(db_bytes < self.db_limit, "F02_DATABASE_GROWTH")
        require(not app["oom"] and not pg["oom"], "F02_OOM")
        require(app["rss_peak"] < 2.75*GIB, "F02_APP_MEMORY")
        require(pg["peak"] < .9*3*GIB, "F02_PG_MEMORY")


def measure_host(vhdx):
    """Bounded active-disk observation; dynamic capacity is not file identity.

    The read handle stays open across both pathname allocation reads. On Windows
    Python's CRT open shares reads/writes, but not deletion: replacement cannot
    occur between the identity checks (including an otherwise invisible ABA).
    No retries. Increasing capacities use maxima, free space the minimum; a
    shrinking or contradictory observation is unconfirmed, never clamped to zero.
    The immutable R6 sampler and FACTOR-02 growth limits remain unchanged.
    """
    from scripts.diagnostics import factor_recovery_r6_host_disk_guard as disk

    began, epoch = monotonic(), time()
    path = disk.checked_host_path(vhdx)
    require(path == disk.discover_vhdx(), "F02_CONFIGURED_VHDX_MISMATCH")
    records, volumes, metrics, allocations = [], [], [], []
    with path.open("rb") as held:
        for index in range(3):
            require(disk.checked_host_path(vhdx) == path == disk.discover_vhdx(),
                    "F02_CONFIGURED_VHDX_MISMATCH")
            record = disk.file_metadata(path)
            volume = disk.fixed_volume(path, disk.volume_root, disk.volume_type,
                                       disk.volume_identity)
            stable = {k: record[k] for k in ("device", "inode")}
            handle = os.fstat(held.fileno())
            require(stable == dict(device=handle.st_dev, inode=handle.st_ino)
                    and (not records or stable == {k: records[0][k] for k in stable})
                    and (not volumes or volume == volumes[0]), "F02_VHDX_IDENTITY")
            records.append(record)
            volumes.append(volume)
            metrics.append(disk.disk_metrics(volume["root"], shutil.disk_usage))
            if index < 2:
                allocation = allocated_bytes(path)
                require(type(allocation) is int and allocation > 0, "F02_ALLOCATED_SIZE_FAILED")
                allocations.append(allocation)
        require(all(records[i]["size"] <= records[i+1]["size"]
                    and records[i]["modified_ns"] <= records[i+1]["modified_ns"]
                    for i in range(2)) and allocations[0] <= allocations[1]
                and len({v["total_bytes"] for v in metrics}) == 1
                and max(allocations) <= metrics[0]["total_bytes"],
                "F02_VHDX_CAPACITY_INCONSISTENT")
        # Both independent clocks must retain the original five-second freshness.
        elapsed, wall = monotonic()-began, time()-epoch
        require(all(math.isfinite(v) and 0 <= v <= 5 for v in (elapsed, wall))
                and abs(elapsed-wall) <= 1, "F02_SAMPLE_STALE")
    return {"identity": dict(volume=volumes[0]["identity"], **stable),
            "host_free": min(v["free_bytes"] for v in metrics),
            "logical": max(v["size"] for v in records), "allocated": max(allocations)}
