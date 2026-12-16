"""Explicit, synthetic PG17 business measurement; never reads .env.

Run in a fresh process. TEST_DATABASE_URL, marker and physical ID are mandatory.
Legacy modes use the existing isolation helper. FACTOR-02 retains databases for
an independently verified supervisor; it never drops one inside the executor.
"""

import argparse
import cProfile
import functools
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
from collections import Counter
from contextlib import nullcontext
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from time import monotonic, process_time


def main():
    from scripts.factor02_measurement import reset_startup, startup_phase

    reset_startup()

    def startup(stage):
        return startup_phase(stage) if "--factor-02" in sys.argv else nullcontext()

    with startup("ARGUMENTS"):
        parser = argparse.ArgumentParser(description=__doc__,
                                        exit_on_error="--factor-02" not in sys.argv)
        if "--factor-02" in sys.argv:
            def argument_error(_message):
                raise ValueError("F02_ARGUMENTS")
            parser.error = argument_error
        parser.add_argument("--stocks", type=int, default=4)
        parser.add_argument("--months", type=int, choices=(1, 3, 12), default=1)
        parser.add_argument("--output", type=Path, required=True)
        parser.add_argument("--optimized", action="store_true")
        parser.add_argument("--profile", action="store_true")
        parser.add_argument("--candidate-diagnostics", action="store_true")
        parser.add_argument("--implementation-sha")
        parser.add_argument("--biz03-once", action="store_true")
        parser.add_argument("--phase-file", type=Path)
        parser.add_argument("--factor-02", action="store_true")
        parser.add_argument(
            "--arm", choices=("baseline", "input-reuse", "raw-preflight", "cpu", "cpu-input-reuse")
        )
        parser.add_argument("--run-id")
        parser.add_argument("--supervisor-lease", type=Path)
        parser.add_argument("--execution-identity", type=Path)
        parser.add_argument("--source-verify-opt", choices=("OFF", "ON"))
        parser.add_argument("--factor-cpu-opt", choices=("OFF", "ON"))
        parser.add_argument("--factor-input-reuse-opt", choices=("OFF", "ON"))
        parser.add_argument("--candidate-lookup-opt", choices=("OFF", "ON"))
        parser.add_argument("--recalc-latency-opt", choices=("OFF", "ON"))
        args = parser.parse_args()
        if sum(value == "--arm" or value.startswith("--arm=") for value in sys.argv[1:]) > 1:
            parser.error("only one --arm is allowed")
    measure = None
    factor02_state = {}
    if args.factor_02:
        from scripts.factor02_measurement import Evidence, configure, wait_for_supervisor, write_new

        args.arm = args.arm or "baseline"
        with startup("ARGUMENTS"):
            factor02_state["flags"] = configure(args, os.environ)
            if Path(".env").exists():
                raise ValueError("F02_ENV_FILE_FORBIDDEN")
        from scripts.factor02_runtime_contract import executor_identity

        args.execution_expected = executor_identity(
            args.execution_identity, args.run_id, Path.cwd())
        expected_vals = args.execution_expected.values()
        if args.recalc_latency_opt is not None:
            if (expected_vals.get("execution_mode") != "factor08-compare"
                    or args.source_verify_opt != "ON"
                    or args.factor_cpu_opt != "ON"
                    or args.factor_input_reuse_opt != "OFF"
                    or args.candidate_lookup_opt != "OFF"
                    or args.recalc_latency_opt != expected_vals.get("optimization_mode")):
                raise ValueError("F02_EXECUTION_CONFIG")
        elif args.candidate_lookup_opt is not None:
            if (expected_vals.get("execution_mode") != "factor06-compare"
                    or args.source_verify_opt != "ON"
                    or args.factor_cpu_opt != "ON"
                    or args.factor_input_reuse_opt != "OFF"
                    or args.candidate_lookup_opt != expected_vals.get("optimization_mode")):
                raise ValueError("F02_EXECUTION_CONFIG")
        elif args.factor_input_reuse_opt is not None:
            if (expected_vals.get("execution_mode") != "factor05-compare"
                    or args.source_verify_opt != "ON"
                    or args.factor_cpu_opt != "ON"
                    or args.factor_input_reuse_opt != expected_vals.get("optimization_mode")):
                raise ValueError("F02_EXECUTION_CONFIG")
        elif args.factor_cpu_opt is not None:
            if (expected_vals.get("execution_mode") != "factor04-compare"
                    or args.source_verify_opt != "ON"
                    or args.factor_cpu_opt != expected_vals.get("optimization_mode")):
                raise ValueError("F02_EXECUTION_CONFIG")
        elif args.source_verify_opt != expected_vals.get("optimization_mode"):
            raise ValueError("F02_EXECUTION_CONFIG")
        wait_for_supervisor(args.supervisor_lease, args.run_id, expected=args.execution_expected)
        with startup("MEASUREMENT_SETUP"):
            measure = Evidence()
            # Also bounds PG connection/CREATE/migration waits.
            measure.watch_supervisor(None, args)
    elif any((args.arm, args.run_id, args.supervisor_lease, args.execution_identity,
              args.source_verify_opt, args.factor_cpu_opt, args.factor_input_reuse_opt,
              args.candidate_lookup_opt, args.recalc_latency_opt)):
        parser.error("FACTOR-02 arguments require --factor-02")
    channel = None
    sql_snapshot = None
    if args.biz03_once:
        from scripts.biz_perf_03_b_once import Channel, require, validate_single_mode

        validate_single_mode(args, os.environ)
        channel = Channel(args.phase_file)
        require(str(Path("/proc/self/ns/net").stat().st_ino)
                == os.environ.get("BIZ03_EXPECTED_NET_INODE"), "NETWORK_ISOLATION")
        channel.emit("initializing")
    elif args.phase_file is not None:
        parser.error("phase-file requires the separate single-run mode")
    if not 1 <= args.stocks <= 5000:
        parser.error("stocks must be between 1 and 5000")
    from scripts.v14_test_database import verified_test_url

    with startup("PG_IDENTITY"):
        url = verified_test_url()  # Before importing any business/settings module.
    os.environ["DATABASE_URL"] = url.render_as_string(hide_password=False)
    os.environ["TUSHARE_TOKEN"] = "synthetic-business-performance"
    os.environ["LLM_ENABLED"] = "false"
    if not measure:
        os.environ["FACTOR_INPUT_REUSE_ENABLED"] = str(args.optimized).lower()
        os.environ["RAW_PREFLIGHT_BATCH_ENABLED"] = str(args.optimized).lower()
        os.environ["FACTOR_CPU_OPTIMIZATION_ENABLED"] = str(args.optimized).lower()
    with startup("BUSINESS_CONFIGURATION"):
        from app.core.config import Settings

        Settings.model_config = {**Settings.model_config, "env_file": None}
        import psycopg
        import pytest
        from app.core.config import ROOT_DIR, get_settings
        from app.models import market_data as m
        from app.models.data_publication import DataPublication
        from app.models.job import JobRun
        from app.services.calculation_progress import ProgressStep
        from app.services.data_publication import MODELS
        from app.services.job_worker import claim_next_job, execute_claimed_job
        from app.services.recalculation import create_recalculation_job
        from sqlalchemy import DateTime, event, insert, text

        search_path = list(sys.path)
        from scripts.publication_candidate_benchmark_v13 import rss_bytes

        sys.path[:] = search_path
        from scripts.v14_test_database import isolated_v14_database

    with startup("CHECKOUT"):
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        dirty = bool(subprocess.check_output(
            ["git", "-c", "core.autocrlf=true", "diff", "--name-only"], text=True).strip())
        if channel:
            require(head == args.implementation_sha == os.environ.get("BIZ03_TARGET_SHA")
                    and not dirty, "SOURCE_IDENTITY")
        report = {"schema": "biz-perf-01.v1", "head_sha": head, "dirty_tree": dirty,
                  "optimized": args.optimized, "stocks": args.stocks, "months": args.months,
                  "environment": platform.platform(), "status": "PERFORMANCE_OPEN",
                  "cloud_status": "REAL_CLOUD_RECALC_NOT_AUTHORIZED", "runs": []}
        source_files = {}
        canonical_sources = {}
        for directory in ("backend", "config", "migrations"):
            for path in sorted((ROOT_DIR / directory).rglob("*")):
                if path.is_file() and path.suffix in {".py", ".yaml"}:
                    content = path.read_bytes()
                    key = path.relative_to(ROOT_DIR).as_posix()
                    source_files[key] = hashlib.sha256(content).hexdigest()
                    canonical_sources[key] = hashlib.sha256(
                        content.replace(b"\r\n", b"\n")).hexdigest()
        report["implementation_sources"] = source_files
        report["implementation_sha256"] = hashlib.sha256(json.dumps(
            source_files, sort_keys=True).encode()).hexdigest()
        report["git_text_sources_sha256"] = hashlib.sha256(json.dumps(
            canonical_sources, sort_keys=True).encode()).hexdigest()
        if args.implementation_sha is not None:
            from scripts.business_source_contract import committed_hashes

            if not re.fullmatch(r"[0-9a-f]{40}", args.implementation_sha):
                raise ValueError("BUSINESS_IMPLEMENTATION_SHA_INVALID")
            paths = subprocess.check_output(["git", "ls-tree", "-r", "--name-only",
                args.implementation_sha, "--", "backend", "config", "migrations"], text=True)
            paths = tuple(p for p in paths.splitlines() if Path(p).suffix in {".py", ".yaml"})
            actual_sources = dict(committed_hashes(Path.cwd(), args.implementation_sha, paths))
            if actual_sources != canonical_sources:
                raise ValueError("BUSINESS_IMPLEMENTATION_BYTES_MISMATCH")
            report["driver_checkout_sha"] = head
            report["head_sha"] = args.implementation_sha
            report["implementation_git_bytes_verified"] = True
        report["harness_sha256"] = hashlib.sha256(Path(__file__).read_bytes().replace(
            b"\r\n", b"\n")).hexdigest()
    report["observation_limits"] = [
        "loopback, not WAN throughput", "driver execution is not exclusive server CPU",
        "progress rows are delivered rows, not wire bytes", "RSS is process-lifetime peak",
        "inclusive stages overlap; do not sum as exclusive overall",
    ]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if measure:
        import importlib.metadata

        with startup("CHECKOUT"):
            require_clean = subprocess.check_output(
                ["git", "-c", "core.autocrlf=true", "status", "--porcelain",
                 "--untracked-files=all"], text=True)
            development = args.execution_expected.values().get("execution_mode") == "smoke"
            if (require_clean.strip() and not development) or args.output.exists():
                raise ValueError("F02_CLEAN_COMMITTED_HARNESS_AND_NEW_OUTPUT_REQUIRED")
        with startup("MEASUREMENT_SETUP"):
            factor02_state.update(harness_sha=head, run_id=args.run_id, status="INCOMPLETE",
                                  business_sha=args.implementation_sha)
            factor02_state["execution_identity"] = args.execution_expected.values()
            factor02_state["sources"] = {p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
                for p in ("scripts/business_recalc_measure.py", "scripts/factor02_measurement.py",
                          "scripts/factor02_supervisor.py", "scripts/business_sql_snapshot.py",
                          "scripts/v14_test_database.py", "scripts/factor02_runtime_contract.py")}
            write_new(args.output.with_suffix(".start.json"), factor02_state)
            report.update(schema="factor02.measurement.v1", run_id=args.run_id,
                          theme_coverage="CORE_WITH_THEME_UNAVAILABLE",
                          cache_state="seed-warmed / OS cache uncontrolled", evaluate_signals=False,
                          harness_sha=head, factor02=factor02_state)
            report["dependencies"] = {name: importlib.metadata.version(name)
                for name in ("pandas", "numpy", "psycopg", "SQLAlchemy", "alembic")}
            report["python_version"] = platform.python_version()
    monkeypatch = pytest.MonkeyPatch()
    candidate_observer = None
    try:
        if measure:
            from scripts.factor02_measurement import owned_database

        with (owned_database(monkeypatch, args, factor02_state) if measure
              else isolated_v14_database(monkeypatch)) as (factory, engine):
            # Heartbeat and checkpoint must use the SAME newly-owned test DB.
            monkeypatch.setattr("app.services.job_worker.SessionLocal", factory)
            with startup("BUSINESS_CONFIGURATION"):
                settings = get_settings()
                if measure:
                    from scripts.factor02_measurement import FLAGS

                    if {key: getattr(settings, key) for key in FLAGS} != factor02_state["flags"]:
                        raise ValueError("F02_EFFECTIVE_FLAGS_MISMATCH")
                    expected_opt_bool = args.source_verify_opt == "ON"
                    if getattr(settings, "source_verify_optimization_enabled", False) is not (
                        expected_opt_bool
                    ):
                        raise ValueError("F02_EFFECTIVE_FLAGS_MISMATCH")
                    expected_lookup_bool = args.candidate_lookup_opt == "ON"
                    if getattr(
                        settings, "publication_candidate_lookup_optimization_enabled", False
                    ) is not expected_lookup_bool:
                        raise ValueError("F02_EFFECTIVE_FLAGS_MISMATCH")
                    expected_recalc_bool = args.recalc_latency_opt == "ON"
                    if getattr(
                        settings, "recalculation_latency_optimization_enabled", False
                    ) is not expected_recalc_bool:
                        raise ValueError("F02_EFFECTIVE_FLAGS_MISMATCH")
                with startup("MEASUREMENT_SETUP"):
                    measure.install(monkeypatch, engine)
                    measure.watch_supervisor(factory, args)
            if channel:
                require(all(getattr(settings, key.lower()) is False for key in (
                    "FACTOR_INPUT_REUSE_ENABLED", "RAW_PREFLIGHT_BATCH_ENABLED",
                    "FACTOR_CPU_OPTIMIZATION_ENABLED", "AB_MERGE_READ_ENABLED",
                    "PERF_DIAGNOSTICS_ENABLED")), "FLAGS_MUST_BE_FALSE")
            if settings.ab_merge_read_enabled:
                raise RuntimeError("BUSINESS_MEASUREMENT_AB_MUST_REMAIN_OFF")
            from app.services.job_guard import data_queue_identity

            report["financial_identity"] = data_queue_identity()
            report["cpu_count"] = os.cpu_count()
            start = date(2025, 1, 1)
            end = date(2025, args.months + 1, 1) - timedelta(days=1) if args.months < 12 \
                else date(2025, 12, 31)
            first = start - timedelta(days=900)
            days = [first + timedelta(days=i) for i in range((end - first).days + 1)]
            opens = [day for day in days if day.weekday() < 5]
            codes = [f"{i:06d}.SZ" for i in range(1, args.stocks + 1)]
            frozen = datetime(2026, 10, 27, tzinfo=UTC)

            def seed_rows(db, model, rows):
                timestamp_columns = [c.name for c in model.__table__.columns
                                     if isinstance(c.type, DateTime)]
                for row in rows:
                    for column in timestamp_columns:
                        row.setdefault(column, frozen)
                if rows:
                    db.execute(insert(model), rows)

            with (measure.phase("initialization", "seed") if measure else nullcontext()):
                with factory() as db:
                    seed_rows(db, m.TradeCalendar, [dict(cal_date=d, is_open=d.weekday() < 5)
                                                   for d in days])
                    seed_rows(db, m.StockBasic, [dict(ts_code=c, name="synthetic",
                        list_status="L", list_date=first, exchange="SZSE") for c in codes])
                    seed_rows(db, m.Sector, [dict(sector_id=101, source="SW", source_code="BIZ",
                                                name="synthetic", level="L1")])
                    db.flush()
                    seed_rows(db, m.SectorMember, [dict(sector_id=101, ts_code=c,
                                                       valid_from=first) for c in codes])
                    for day_index, day in enumerate(opens):
                        rows = [dict(trade_date=day, ts_code=c, open=20, high=20.1,
                                     low=19.9, close=20, pre_close=20, pct_chg=0,
                                     vol=100000, amount=1000000) for c in codes]
                        seed_rows(db, m.StockDaily, rows)
                        seed_rows(db, m.StockAdjFactor, [dict(trade_date=day, ts_code=c,
                                                            adj_factor=1) for c in codes])
                        seed_rows(db, m.StockDailyBasic, [dict(trade_date=day, ts_code=c,
                            close=20, total_mv=1000000, circ_mv=1000000) for c in codes])
                        seed_rows(db, m.StockLimitDaily, [dict(trade_date=day, ts_code=c,
                            pre_close=20, up_limit=22, down_limit=18) for c in codes])
                        seed_rows(db, m.IndexDaily, [{**rows[0], "ts_code": c}
                            for c in settings.strategy["benchmark"]["market_indices"]])
                        seed_rows(db, m.DataQualityDaily, [dict(trade_date=day, dataset=d,
                            status="PASS", expected_rows=0, actual_rows=0)
                            for d in ("stock_st", "suspend_d")])
                        if day_index % 30 == 0:
                            db.commit()
                    db.commit()
                    report["server_version"] = db.scalar(text("SHOW server_version"))
                    if channel:
                        report["alembic_revision"] = db.scalar(text(
                            "SELECT version_num FROM alembic_version"))
            report["raw_daily_rows"] = len(opens) * len(codes)
            report["dataset_protocol"] = "constant-price-frozen-audit-v2"
            report["raw_snapshot"] = {}
            with factory() as db, (measure.phase("verification", "input_snapshot")
                                  if measure else nullcontext()):
                db.execute(text("SET LOCAL statement_timeout='300000'"))
                for model in (m.StockBasic, m.TradeCalendar, m.StockDaily, m.StockAdjFactor,
                              m.StockDailyBasic, m.StockLimitDaily, m.IndexDaily,
                              m.StockStDaily, m.StockSuspendDaily, m.DataQualityDaily,
                              m.Sector, m.SectorMember):
                    name = model.__tablename__
                    order = ",".join(f'a."{c.name}"' for c in model.__table__.primary_key)
                    day = 'a."trade_date"' if "trade_date" in model.__table__.c else "NULL::date"
                    value = db.execute(text(f"""SELECT COALESCE(sum(n),0),
                        encode(sha256(convert_to(COALESCE(string_agg(digest,'' ORDER BY day),''),
                        'UTF8')),'hex') FROM (SELECT {day} AS day, count(*) n,
                          encode(sha256(convert_to(string_agg(encode(sha256(convert_to(
                            to_jsonb(a)::text,'UTF8')),'hex'),'' ORDER BY {order}),
                          'UTF8')),'hex') digest FROM public.\"{name}\" a GROUP BY {day}) q"""
                    )).one()
                    report["raw_snapshot"][name] = dict(rows=int(value[0]), sha256=value[1])
            if channel:
                actual = report["raw_snapshot"]["stock_daily"]["rows"]
                require(actual == report["raw_daily_rows"] == 2660 and actual <= 5000,
                        "RAW_ROWS")
                require(report["raw_snapshot"]["stock_basic"]["rows"] == 4, "STOCK_COUNT")
            from app.services.recalculation import _factor_warmup_start, _month_chunks

            with factory() as db:
                warmup = _factor_warmup_start(db, start)
            report["windows"] = dict(request_start=start.isoformat(), request_end=end.isoformat(),
                warmup_start=warmup.isoformat(), factor_chunks=[dict(start=lo.isoformat(),
                    end=hi.isoformat(), input_start=(lo - timedelta(days=430)).isoformat())
                    for lo, hi in _month_chunks(warmup, end)])
            report["dataset_sha256"] = hashlib.sha256(json.dumps(
                report["raw_snapshot"], sort_keys=True,
            ).encode()).hexdigest()
            if measure:
                from scripts.factor02_measurement import SCALES, verify_lease

                with startup("BUSINESS_CONFIGURATION"):
                    expected = SCALES[args.stocks, args.months]
                    actual = (report["raw_daily_rows"], len(report["windows"]["factor_chunks"]))
                    if actual != expected:
                        raise ValueError("F02_FIXTURE_IDENTITY")
                with startup("LEASE_VALIDATION"):
                    verify_lease(args.supervisor_lease, args.run_id,
                                 expected=args.execution_expected)
            from scripts.business_sql_snapshot import RootCounts, build

            counts = RootCounts() if channel else Counter()
            seconds = Counter()
            stages = Counter()
            delivered_rows = Counter()
            sql_by_stage, seconds_by_stage = Counter(), Counter()
            sql_digests, sql_failures = Counter(), []
            fetches = []
            recent_stage = {"name": "job.orchestration"}
            for cursor_class in (() if measure else (psycopg.Cursor, psycopg.ServerCursor)):
                for method_name in ("fetchone", "fetchmany", "fetchall"):
                    method = getattr(cursor_class, method_name)

                    def observe_fetch(original, cursor_kind, operation):
                        @functools.wraps(original)
                        def fetch(cursor, *values, **keywords):
                            began = monotonic()
                            result = original(cursor, *values, **keywords)
                            elapsed = monotonic() - began
                            number = (int(result is not None) if operation == "fetchone"
                                      else len(result))
                            first_row = (result if operation == "fetchone" else result[0]) \
                                if number else ()
                            estimate = sum(
                                len(v.encode("utf-8")) if isinstance(v, str)
                                else 1 if v is None or isinstance(v, bool) else 8
                                for v in first_row)
                            fetches.append(dict(stage=recent_stage["name"], cursor=cursor_kind,
                                operation=operation, rows=number, seconds=elapsed,
                                scalar_payload_estimate_bytes=estimate * number))
                            if len(fetches) > 100000:
                                raise RuntimeError("BUSINESS_MEASUREMENT_FETCH_EVIDENCE_BUDGET")
                            return result
                        return fetch

                    monkeypatch.setattr(cursor_class, method_name,
                        observe_fetch(method, cursor_class.__name__, method_name))
            rr_checks = []
            plan_input = {}
            capture_plan = {"lookup": False}
            cache_peak = {"bytes": 0}
            chunk_reuse_records = []
            current_chunk_record = {"active": None}
            from app.services.factors.service import FactorService

            calculate = FactorService.recalc
            original_read_input = FactorService._read_input

            @functools.wraps(original_read_input)
            def observed_read_input(service, statement, *, name, **window):
                rec = current_chunk_record["active"]
                if not measure or rec is None:
                    return original_read_input(service, statement, name=name, **window)
                win = getattr(service, "input_window", None)
                prev_entry = win.entries.get(name) if win is not None else None
                sql_rows_before = measure.delivered_rows.get(name, 0)
                t0 = monotonic()
                frame = original_read_input(service, statement, name=name, **window)
                elapsed = monotonic() - t0
                sql_rows_fetched = measure.delivered_rows.get(name, 0) - sql_rows_before
                output_rows = int(len(frame))
                reused_rows = max(0, output_rows - sql_rows_fetched) if win is not None else 0
                after_entry = win.entries.get(name) if win is not None else None
                retained_blocks = len(after_entry[2]) if after_entry is not None else 0
                cache_mode = (
                    "disabled" if win is None
                    else "full_hit" if (window.get("start") is None and prev_entry is not None)
                    else "incremental" if prev_entry is not None
                    else "cold_load"
                )
                rec["reads"].append(dict(
                    name=name,
                    cache_mode=cache_mode,
                    sql_executed=cache_mode != "full_hit",
                    sql_rows_fetched=int(sql_rows_fetched),
                    output_rows=output_rows,
                    reused_rows=int(reused_rows),
                    retained_blocks=int(retained_blocks),
                    read_seconds=round(elapsed, 6),
                ))
                return frame

            @functools.wraps(calculate)
            def observed_recalc(service, *values, **keywords):
                rec = None
                if measure:
                    start_arg = values[0] if len(values) > 0 else keywords.get("start")
                    end_arg = values[1] if len(values) > 1 else keywords.get("end")
                    rec = dict(
                        chunk_index=len(chunk_reuse_records) + 1,
                        start=start_arg.isoformat() if hasattr(start_arg, "isoformat") else None,
                        end=end_arg.isoformat() if hasattr(end_arg, "isoformat") else None,
                        reads=[],
                    )
                    chunk_reuse_records.append(rec)
                    current_chunk_record["active"] = rec
                try:
                    return calculate(service, *values, **keywords)
                finally:
                    window = getattr(service, "input_window", None)
                    cache_peak["bytes"] = max(cache_peak["bytes"],
                        getattr(window, "peak_bytes", 0))
                    if rec is not None:
                        rec["retained_bytes_after"] = int(getattr(window, "bytes", 0))
                        rec["peak_bytes_so_far"] = int(getattr(window, "peak_bytes", 0))
                        rec["rss_bytes_after"] = int(rss_bytes())
                    current_chunk_record["active"] = None

            monkeypatch.setattr(FactorService, "_read_input", observed_read_input)
            monkeypatch.setattr(FactorService, "recalc", observed_recalc)
            original_report = ProgressStep.report

            def observe_step(step, phase, **kwargs):
                recent_stage["name"] = step.name
                previous_phase, operation_started = step.phase, step.operation_started
                original_report(step, phase, **kwargs)
                if phase == "complete":
                    stages[step.name] += monotonic() - step.started
                    delivered_rows[step.name] += kwargs.get("completed_rows", 0)
                    if channel and channel.root_started is not None:
                        channel.emit("root", stage_seconds=dict(stages), sql_counts=counts.copy())
                    if step.kind == "publish":
                        stages["publish_inclusive"] += monotonic() - step.started
                if phase == "store" and step.kind == "publish" \
                        and previous_phase == "lookup_published":
                    stages["preimage_verify_inclusive"] += monotonic() - operation_started
                if phase == "complete" and step.name == "market.factors":
                    with engine.connect().execution_options(
                            isolation_level="REPEATABLE READ") as reader:
                        reader.execute(text("SET TRANSACTION READ ONLY"))
                        rr_checks.append(reader.scalar(text(
                            "SELECT count(*) FROM public.stock_factor_daily")) == 0)

            if not measure:
                monkeypatch.setattr(ProgressStep, "report", observe_step)
            from app.services.data_publication import PublicationWorkspace

            for method_name in (() if measure else ("_lookup_batch", "_store_batch")):
                original = getattr(PublicationWorkspace, method_name)

                def instrument(method, label):
                    @functools.wraps(method)
                    def measured(*values, **keywords):
                        began = monotonic()
                        previous = recent_stage["name"]
                        recent_stage["name"] = label
                        capture_plan["lookup"] = label == "candidate_lookup_batch"
                        try:
                            return method(*values, **keywords)
                        finally:
                            stages[label] += monotonic() - began
                            capture_plan["lookup"] = False
                            recent_stage["name"] = previous
                    return measured

                monkeypatch.setattr(PublicationWorkspace, method_name,
                                    instrument(original, "candidate" + method_name))

            def before(conn, cursor, statement, parameters, context, many):
                context.biz_started = monotonic()
                context.biz_stage = context.execution_options.get(
                    "calculation_query_name", recent_stage["name"])
                operation = statement.lstrip().split(None, 1)[0].upper()
                if channel:
                    context.biz_counted = counts.begin(operation)
                    if not context.biz_counted:
                        return
                else:
                    counts[operation] += 1
                sql_by_stage[context.biz_stage] += 1
                sql_digests[hashlib.sha256(statement.encode()).hexdigest()] += 1
                if (capture_plan["lookup"] and not plan_input
                        and statement.lstrip().startswith("WITH")):
                    plan_input.update(statement=statement, parameters=parameters)

            def after(conn, cursor, statement, parameters, context, many):
                if channel:
                    if not context.biz_counted:
                        return
                    counts.end()
                    context.biz_counted = False
                # Only fixed SQL operation labels, never SQL or bind values.
                operation = statement.lstrip().split(None, 1)[0].upper()
                seconds[operation] += monotonic() - context.biz_started
                seconds_by_stage[context.biz_stage] += monotonic() - context.biz_started

            def failed(context):
                execution = context.execution_context
                if channel and getattr(execution, "biz_counted", False):
                    counts.end()
                    execution.biz_counted = False
                sql_failures.append(dict(error_class=type(context.original_exception).__name__,
                    sqlstate=getattr(context.original_exception, "sqlstate", None),
                    stage=getattr(context.execution_context, "biz_stage", None)))

            if not measure:
                event.listen(engine, "before_cursor_execute", before)
                event.listen(engine, "after_cursor_execute", after)
                event.listen(engine, "handle_error", failed)
            if args.candidate_diagnostics:
                from scripts.business_candidate_observer import CandidateObserver

                candidate_observer = CandidateObserver(engine, monkeypatch, rss_bytes)
            started, cpu = monotonic(), process_time()
            profile = cProfile.Profile()
            if args.profile:
                profile.enable()
            if channel:
                channel.begin_root()
            if measure:
                with startup("ROOT_START"):
                    write_new(args.output.with_suffix(".root-start.json"),
                              dict(run_id=args.run_id, started_epoch=datetime.now(UTC).timestamp()))
                    measure.begin_root()
            with (measure.root_session(args, factory) if measure else factory()) as db:
                with (measure.phase("task_control", "enqueue") if measure else nullcontext()):
                    if measure:
                        measure.root_boundary(args, db)
                    job = create_recalculation_job(db, start=start, end=end,
                        evaluate_signals=False, mode="manual")
                if measure:
                    report["root_job_id"] = str(job.id)
                    measure.root_id = str(job.id)
                    write_new(args.output.with_suffix(".root.json"),
                              dict(run_id=args.run_id, job_id=str(job.id),
                                   created_epoch=datetime.now(UTC).timestamp()))
                if channel:
                    report["root_job_id"] = str(job.id)
                with (measure.phase("task_control", "claim") if measure else nullcontext()):
                    if measure:
                        measure.root_boundary(args, db)
                    identity = claim_next_job(db, "biz-perf-isolated")
                db.refresh(job)
                if measure and identity != job.id:
                    raise ValueError("F02_CLAIM_IDENTITY")
                if channel:
                    require(identity == job.id, "CLAIM_IDENTITY")
                execution_started = monotonic() if channel else None
                source_metrics = None
                source_verify_opt = getattr(args, "source_verify_opt", None)
                if measure:
                    from app.services.calculation_policy import (
                        SourceVerifyMetrics,
                        active_source_metrics,
                    )

                    source_metrics = SourceVerifyMetrics(
                        optimization_mode=source_verify_opt or "OFF"
                    )
                with (measure.phase("business", "worker.execute")
                      if measure else nullcontext()):
                    source_metrics_token = (
                        active_source_metrics.set(source_metrics)
                        if source_metrics is not None else None
                    )
                    try:
                        if measure:
                            measure.root_boundary(args, db)
                        execute_claimed_job(db, identity, expected_worker=job.worker_id,
                                            expected_token=job.execution_token)
                    finally:
                        if source_metrics_token is not None:
                            active_source_metrics.reset(source_metrics_token)
                if measure:
                    measure.freeze_root()
                    report["root_measurement"] = measure.serializable_root()
                    report["source_verify_metrics"] = source_metrics.snapshot()
                    if source_verify_opt is not None:
                        report["factor03_source_verify_mode"] = source_verify_opt
                    factor_cpu_opt = getattr(args, "factor_cpu_opt", None)
                    if factor_cpu_opt is not None:
                        report["factor04_cpu_opt_mode"] = factor_cpu_opt
                    factor_reuse_opt = getattr(args, "factor_input_reuse_opt", None)
                    if factor_reuse_opt is not None:
                        report["factor05_input_reuse_mode"] = factor_reuse_opt
                    candidate_lookup_opt = getattr(args, "candidate_lookup_opt", None)
                    if candidate_lookup_opt is not None:
                        report["factor06_candidate_lookup_mode"] = candidate_lookup_opt
                    recalc_latency_opt = getattr(args, "recalc_latency_opt", None)
                    if recalc_latency_opt is not None:
                        report["factor08_recalc_latency_mode"] = recalc_latency_opt
                    report["factor_input_reuse_chunks"] = chunk_reuse_records
                    if report["root_measurement"]["wall_seconds"] >= {
                            10: 900, 50: 1800, 150: 3600}[args.stocks]:
                        raise ValueError("F02_ROOT_TIMEOUT")
                    terminal_verification_started = monotonic()
                execution_seconds = monotonic() - execution_started if channel else None
                # execute includes the Worker finally/temporary-view cleanup. Freeze
                # before independent terminal reads, hashes and test-database destruction.
                if channel:
                    terminal_counts = counts.freeze()
                    root_ended = monotonic()
                with startup("PUBLICATION"):
                    db.expire_all()
                    result = db.get(JobRun, job.id)
                    ledger = db.get(DataPublication, job.id)
                if channel and result.status == "SUCCESS" and ledger is not None \
                        and ledger.state == "PUBLISHED":
                    sql_snapshot = build(terminal_counts, head_sha=head,
                        root_job_id=report["root_job_id"], started=started, ended=root_ended)
                    report["sql_snapshot"] = sql_snapshot
                profile.disable()
                if args.profile:
                    profile.dump_stats(str(args.output.with_suffix(".prof")))
                report["runs"].append(dict(overall=monotonic() - started,
                    cpu=process_time() - cpu, job_status=result.status,
                    publication_state=ledger.state if ledger else None,
                    error=result.error_message, sql_counts=counts.copy(),
                    sql_driver_seconds=dict(seconds), stage=result.step,
                    stage_seconds=dict(stages), delivered_rows=dict(delivered_rows)))
                report["runs"][-1].update(sql_by_stage=dict(sql_by_stage),
                    sql_driver_seconds_by_stage=dict(seconds_by_stage),
                    sql_digests=dict(sql_digests), sql_failures=sql_failures.copy())
                if measure:
                    # Never retain the legacy normal-mode post-verification timer/counts.
                    report["runs"][-1] = dict(
                        overall=report["root_measurement"]["wall_seconds"],
                        cpu=report["root_measurement"]["process_cpu_seconds"],
                        job_status=result.status,
                        publication_state=ledger.state if ledger else None,
                        sql_counts=report["root_measurement"]["sql_attempts"])
                    if result.status != "SUCCESS" or ledger is None or ledger.state != "PUBLISHED":
                        raise ValueError("F02_TERMINAL_NOT_SUCCESS")
                if channel:
                    report["runs"][-1]["execute_claimed_job_seconds"] = execution_seconds
                    report["runs"][-1].pop("error", None)
                report["fetches"] = fetches.copy()
                report["peak_process_rss_bytes"] = rss_bytes()
                report["peak_retained_input_bytes"] = cache_peak["bytes"]
                if measure:
                    with measure.phase("verification", "pg_stat_snapshot"):
                        pg_stat_row = db.execute(text(
                            """SELECT numbackends, xact_commit, xact_rollback,
                            blks_read, blks_hit, tup_returned, tup_fetched, tup_inserted,
                            tup_updated, tup_deleted, conflicts, temp_files, temp_bytes, deadlocks
                            FROM pg_stat_database WHERE datname = current_database()"""
                        )).mappings().one()
                    report["pg_stat_database_snapshot"] = {
                        k: int(v) for k, v in pg_stat_row.items()
                    }
                report["independent_rr_readers_no_candidate_leak"] = (
                    bool(rr_checks) and all(rr_checks))
                report["tables"] = {}
                if measure:
                    measure.interval("verification", "terminal_state",
                                     terminal_verification_started, monotonic())
                    output_verification_started = monotonic()
                for model in MODELS:
                    name = model.__tablename__
                    # Normalize only this root UUID; preserve NULL/other sources,
                    # SERIAL IDs, natural keys and every financial field.
                    payload = "to_jsonb(t)-'calculated_at'-'checked_at'-'created_at'"
                    for field in ("calc_run_id", "job_id"):
                        if field in model.__table__.c:
                            payload = (f"jsonb_set({payload}, '{{{field}}}', CASE WHEN "
                                f"t.{field}=:root THEN '\"ROOT\"'::jsonb ELSE "
                                f"COALESCE(to_jsonb(t.{field}), 'null'::jsonb) END)")
                    digest = db.scalar(text(f"""SELECT encode(sha256(convert_to(COALESCE(
                        string_agg(payload, '' ORDER BY payload), ''),'UTF8')),'hex') FROM (
                        SELECT ({payload})::text payload
                        FROM public.\"{name}\" t) q"""), {"root": job.id})
                    report["tables"][name] = digest
                report["root_row_counts"] = ledger.row_counts if ledger else None
                report["candidate_source_mismatches"] = db.scalar(text("""SELECT count(*)
                    FROM public.data_publication_row WHERE publication_id=:root
                    AND source_id IS DISTINCT FROM :root"""), {"root": job.id})
                if measure:
                    report["independent_rr_readers_no_candidate_leak"] = (
                        report["root_measurement"]["rr_no_candidate_leak"])
                    if (report["candidate_source_mismatches"] != 0
                            or not report["independent_rr_readers_no_candidate_leak"]
                            or any((report["root_row_counts"] or {}).get(table, 0) <= 0
                                   for table in ("stock_factor_daily", "stock_state_daily",
                                                 "stock_opportunity_daily", "market_daily"))):
                        raise ValueError("F02_OUTPUT_IDENTITY")
                    measure.interval("verification", "output_digest_and_identity",
                                     output_verification_started, monotonic())
            if plan_input and not channel:
                if measure:
                    raise ValueError("F02_PLAN_FORBIDDEN")
                # Untimed: only the original SELECT from our disposable synthetic DB.
                with engine.connect() as connection:
                    raw_plan = connection.exec_driver_sql(
                        "EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + plan_input["statement"],
                        plan_input["parameters"]).scalar_one()

                def sanitized_plan(value):
                    allowed = {"Plan", "Plans", "Node Type", "Relation Name", "Index Name",
                        "Actual Rows", "Actual Loops", "Execution Time", "Planning Time",
                        "Shared Hit Blocks", "Shared Read Blocks", "Temp Read Blocks",
                        "Temp Written Blocks", "Actual Total Time", "Actual Startup Time"}
                    if isinstance(value, dict):
                        return {k: sanitized_plan(v) for k, v in value.items() if k in allowed}
                    if isinstance(value, list):
                        return [sanitized_plan(v) for v in value]
                    return value

                report["untimed_candidate_lookup_plan"] = sanitized_plan(raw_plan)
            if measure:
                factor02_state.update(status="COMPLETE", commit="CONFIRMED")
    except Exception as exc:
        if measure:
            from scripts.factor02_measurement import executor_failure_details

            try:
                details = executor_failure_details(exc)
            except Exception:
                details = dict(error_class="Exception", error_code="F02_MEASUREMENT_FAILED")
            report["failure_class"] = details["error_class"]
            factor02_state.update(status="FAILED", **details, commit="UNCONFIRMED")
        else:
            report["failure_class"] = type(exc).__name__
        if channel:
            from scripts.biz_perf_03_b_once import clean_error

            channel.fail(clean_error(exc))
        raise
    finally:
        if measure:
            active_error = sys.exc_info()[0]
            if active_error is not None:
                factor02_state.update(status="FAILED", commit="UNCONFIRMED")
                factor02_state.setdefault("error_class", "Exception")
                factor02_state.setdefault("error_code", "F02_MEASUREMENT_FAILED")
            try:
                with startup("CLEANUP"):
                    measure.close()
            except Exception as cleanup_error:
                factor02_state.update(status="FAILED", commit="UNCONFIRMED",
                                      cleanup_error=type(cleanup_error).__name__)
                if active_error is None:
                    raise RuntimeError("F02_OBSERVER_EXIT_UNCONFIRMED") from None
            finally:
                monkeypatch.undo()
                report["factor02_sql_all_phases"] = [dict(domain=k[0], stage=k[1], kind=k[2],
                    **dict(v)) for k, v in measure.all_sql.items()]
                report["outside_root_intervals"] = [v for v in measure.calls
                    if measure.root_started is None or v["end"] <= measure.root_started
                    or measure.root_ended is not None and v["start"] >= measure.root_ended]
                report["container_preparation_seconds"] = "NOT_MEASURED"
                write_new(args.output, report)
                from scripts.factor02_measurement import executor_terminal_metrics

                write_new(args.output.with_suffix(".executor-final.json"), dict(
                    executor_terminal_metrics(), run_id=args.run_id,
                    harness_sha=factor02_state["harness_sha"]))
        elif channel:
            from scripts.biz_perf_03_b_once import write_json

            try:
                if candidate_observer is not None:
                    report["candidate_diagnostics"] = candidate_observer.close()
            except BaseException:
                channel.fail("BIZ03_OBSERVER_CLEANUP_INCOMPLETE")
            finally:
                monkeypatch.undo()
                write_json(args.output, report)
        else:
            if candidate_observer is not None:
                report["candidate_diagnostics"] = candidate_observer.close()
            monkeypatch.undo()
            args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    if channel:
        if sql_snapshot is None or channel.failure is not None:
            channel.fail("BIZ03_SQL_TERMINAL_INCOMPLETE")
            raise SystemExit(1)
        channel.emit("result", sql_counts=sql_snapshot["counts"], sql_snapshot=sql_snapshot)
    else:
        print(json.dumps({"output": str(args.output), "runs": report["runs"]}))
    if any(r["job_status"] != "SUCCESS" or r["publication_state"] != "PUBLISHED"
           for r in report["runs"]):
        raise SystemExit(1)


if __name__ == "__main__":
    if "--biz03-once" in sys.argv or "--factor-02" in sys.argv:
        try:
            main()
        except BaseException as exc:
            # Do not expose arbitrary SQLAlchemy/driver traceback in public logs.
            if "--factor-02" in sys.argv:
                from scripts.factor02_measurement import (
                    executor_failure_details,
                    record_executor_failure,
                )

                recorded = record_executor_failure(sys.argv[1:], exc)
                try:
                    error_class = executor_failure_details(exc)["error_class"]
                except Exception:
                    error_class = "Exception"  # Diagnostic failure never exposes a traceback.
                print(json.dumps(dict(error_class=error_class,
                                      error_code="F02_STARTUP_OR_EXECUTOR_FAILURE",
                                      failure_recorded=recorded)))
            print("F02_MEASUREMENT_INCOMPLETE" if "--factor-02" in sys.argv
                  else "BIZ03_MEASUREMENT_INCOMPLETE")
            raise SystemExit(1) from None
    else:
        main()
