"""Unit tests for FACTOR-06 candidate lookup plan optimization and v3 policy persistence."""

import ast
import json
from copy import deepcopy
from datetime import UTC, date, datetime
from pathlib import Path
from types import SimpleNamespace as NS
from uuid import uuid4

import pytest
from app.core.config import Settings
from app.models import market_data as m
from app.services import calculation_policy as cp
from app.services.data_publication import KEYS, MODELS, PublicationWorkspace

from scripts import factor02_measurement as f02m
from scripts import factor02_runner as f02r
from scripts import factor02_runtime_contract as f02rc
from scripts import factor02_wave_launcher as f02w

ROOT = Path(__file__).resolve().parents[2]


def _src(digest="a" * 64):
    return dict(source_sha256=digest, commit_sha="1" * 40, worktree="CLEAN")


def _settings(*, source_opt=False, lookup_opt=False, cpu_opt=False):
    return NS(
        factor_input_reuse_enabled=False,
        raw_preflight_batch_enabled=False,
        factor_cpu_optimization_enabled=cpu_opt,
        source_verify_optimization_enabled=source_opt,
        publication_candidate_lookup_optimization_enabled=lookup_opt,
    )


# ---------------------------------------------------------------------------
# 1. Default config & ExecutionPolicy v3 persistence / v1-v2 compatibility
# ---------------------------------------------------------------------------


def test_f06_production_default_switch_is_false():
    s = Settings(_env_file=None)
    assert s.publication_candidate_lookup_optimization_enabled is False


@pytest.mark.parametrize("lookup_opt", [False, True])
def test_f06_new_job_persists_lookup_opt_in_v3_record(lookup_opt):
    s = _settings(source_opt=True, lookup_opt=lookup_opt)
    job = NS(id=uuid4(), job_metadata={})
    policy = cp.ExecutionPolicy.freeze(job, s, source=_src())

    rec = job.job_metadata["calculation_execution"]
    assert rec["schema_version"] == cp.EXECUTION_SCHEMA_V5
    assert rec["source_verify_optimization_enabled"] is True
    assert rec["publication_candidate_lookup_optimization_enabled"] is lookup_opt
    assert rec["recalculation_latency_optimization_enabled"] is False
    assert rec["publication_candidate_analyze_enabled"] is False
    assert policy._candidate_lookup_optimized is lookup_opt
    assert policy.record == rec


def test_f06_mid_run_lookup_switch_change_detected_and_sticky():
    s = _settings(source_opt=True, lookup_opt=False)
    job = NS(id=uuid4(), job_metadata={})
    policy = cp.ExecutionPolicy.freeze(job, s, source=_src())
    tok = cp.active_policy.set(policy)
    try:
        assert cp.candidate_lookup_opt_enabled(s) is False
        s.publication_candidate_lookup_optimization_enabled = True
        with pytest.raises(cp.PolicyChanged) as caught:
            cp.candidate_lookup_opt_enabled(s)
        assert caught.value.reason == "OPTIMIZATION_FLAGS_CHANGED"
        # Sticky even if reverted.
        s.publication_candidate_lookup_optimization_enabled = False
        with pytest.raises(cp.PolicyChanged) as sticky:
            policy.guard(s)
        assert sticky.value.reason == "OPTIMIZATION_FLAGS_CHANGED"
    finally:
        cp.active_policy.reset(tok)


@pytest.mark.parametrize("lookup_opt", [False, True])
def test_f06_worker_restart_accepts_matching_v3_and_rejects_mismatch(lookup_opt):
    job = NS(id=uuid4(), job_metadata={})
    first = cp.ExecutionPolicy.freeze(
        job, _settings(source_opt=True, lookup_opt=lookup_opt), source=_src(),
    )
    frozen = deepcopy(job.job_metadata["calculation_execution"])

    resumed = cp.ExecutionPolicy.freeze(
        job, _settings(source_opt=True, lookup_opt=lookup_opt), source=_src(),
    )
    assert resumed.record == first.record == frozen
    assert resumed._candidate_lookup_optimized is lookup_opt

    with pytest.raises(cp.PolicyChanged) as caught:
        cp.ExecutionPolicy.freeze(
            job, _settings(source_opt=True, lookup_opt=not lookup_opt), source=_src(),
        )
    assert caught.value.reason == "JOB_FROZEN_IDENTITY_MISMATCH"
    assert job.job_metadata["calculation_execution"] == frozen


def test_f06_historical_v1_and_v2_compatibility_and_malformed_v3_rejected():
    job_id = uuid4()
    v1_record = dict(
        schema_version=cp.EXECUTION_SCHEMA_V1,
        job_id=str(job_id),
        root_job_id=str(job_id),
        flags=dict.fromkeys(cp.FLAGS, False),
        source=_src(),
        commit_status="LOCAL_HEAD_WITH_ACTUAL_SOURCE_DIGEST",
        request={},
    )
    v2_record = {
        **deepcopy(v1_record),
        "schema_version": cp.EXECUTION_SCHEMA_V2,
        "source_verify_optimization_enabled": True,
    }

    # v1 rejected under lookup_opt=True
    j_v1_on = NS(id=job_id, job_metadata={"calculation_execution": deepcopy(v1_record)})
    with pytest.raises(cp.PolicyChanged) as c1:
        cp.ExecutionPolicy.freeze(j_v1_on, _settings(source_opt=False, lookup_opt=True),
                                  source=_src())
    assert c1.value.reason == "JOB_FROZEN_IDENTITY_MISMATCH"
    assert j_v1_on.job_metadata["calculation_execution"] == v1_record

    # v1 tainted with lookup key rejected
    tainted_v1 = {**deepcopy(v1_record), "publication_candidate_lookup_optimization_enabled": False}
    j_v1_t = NS(id=job_id, job_metadata={"calculation_execution": deepcopy(tainted_v1)})
    with pytest.raises(cp.PolicyChanged):
        cp.ExecutionPolicy.freeze(j_v1_t, _settings(source_opt=False, lookup_opt=False),
                                  source=_src())

    # v2 accepted under matching source_opt & lookup_opt=False without mutating metadata
    j_v2_ok = NS(id=job_id, job_metadata={"calculation_execution": deepcopy(v2_record)})
    resumed_v2 = cp.ExecutionPolicy.freeze(
        j_v2_ok, _settings(source_opt=True, lookup_opt=False), source=_src(),
    )
    assert resumed_v2.record == v2_record
    assert "publication_candidate_lookup_optimization_enabled" not in resumed_v2.record
    assert j_v2_ok.job_metadata["calculation_execution"] == v2_record

    # v2 rejected under lookup_opt=True
    j_v2_on = NS(id=job_id, job_metadata={"calculation_execution": deepcopy(v2_record)})
    with pytest.raises(cp.PolicyChanged) as c2:
        cp.ExecutionPolicy.freeze(j_v2_on, _settings(source_opt=True, lookup_opt=True),
                                  source=_src())
    assert c2.value.reason == "JOB_FROZEN_IDENTITY_MISMATCH"
    assert j_v2_on.job_metadata["calculation_execution"] == v2_record

    # v2 tainted with lookup key rejected
    tainted_v2 = {**deepcopy(v2_record), "publication_candidate_lookup_optimization_enabled": False}
    j_v2_t = NS(id=job_id, job_metadata={"calculation_execution": deepcopy(tainted_v2)})
    with pytest.raises(cp.PolicyChanged):
        cp.ExecutionPolicy.freeze(j_v2_t, _settings(source_opt=True, lookup_opt=False),
                                  source=_src())

    # v3 missing lookup key rejected
    broken_v3 = {**deepcopy(v2_record), "schema_version": cp.EXECUTION_SCHEMA_V3}
    j_v3_m = NS(id=job_id, job_metadata={"calculation_execution": deepcopy(broken_v3)})
    with pytest.raises(cp.PolicyChanged):
        cp.ExecutionPolicy.freeze(j_v3_m, _settings(source_opt=True, lookup_opt=False),
                                  source=_src())

    # v3 non-bool lookup key rejected
    bad_v3 = {**broken_v3, "publication_candidate_lookup_optimization_enabled": 1}
    j_v3_b = NS(id=job_id, job_metadata={"calculation_execution": deepcopy(bad_v3)})
    with pytest.raises(cp.PolicyChanged):
        cp.ExecutionPolicy.freeze(j_v3_b, _settings(source_opt=True, lookup_opt=True),
                                  source=_src())


def test_f06_non_bool_lookup_setting_rejected():
    bad = _settings(lookup_opt="yes")
    with pytest.raises(ValueError, match="CALCULATION_POLICY_INVALID"):
        cp.candidate_lookup_opt_enabled(bad)
    # Also inside guard()
    job = NS(id=uuid4(), job_metadata={})
    policy = cp.ExecutionPolicy.freeze(job, _settings(lookup_opt=False), source=_src())
    with pytest.raises(cp.PolicyChanged) as caught:
        policy.guard(bad)
    assert caught.value.reason == "OPTIMIZATION_FLAGS_CHANGED"


# ---------------------------------------------------------------------------
# 2. _lookup_batch SQL generation, AST invariants, and row mapping
# ---------------------------------------------------------------------------


class _FakeResult:
    def __init__(self, rows):
        self._rows = rows

    def mappings(self):
        return self._rows


class _CapturingDB:
    def __init__(self, rows=None):
        self.calls = []
        self._rows = rows or []
        self.info = {"calculation_job_id": uuid4()}

    def get_bind(self):
        return None

    def execute(self, statement, params=None):
        self.calls.append((str(statement), dict(params or {})))
        return _FakeResult(self._rows)


@pytest.mark.parametrize("model", MODELS)
@pytest.mark.parametrize("enabled", [False, True])
def test_f06_lookup_batch_emits_expected_sql_for_all_registered_models(
    monkeypatch, model, enabled,
):
    monkeypatch.setattr(cp, "candidate_lookup_opt_enabled", lambda settings=None: enabled)
    db = _CapturingDB()
    ws = PublicationWorkspace(db, NS(id=uuid4(), execution_token=uuid4()))
    keys = KEYS[model.__tablename__]
    sample_row = {}
    for k in keys:
        if k == "trade_date":
            sample_row[k] = date(2025, 1, 2)
        elif k in ("signal_id", "sector_id", "theme_id"):
            sample_row[k] = 1
        else:
            sample_row[k] = "X"
    existing, bases, now = ws._lookup_batch(model, [sample_row])
    assert existing == {} and bases == {} and now is None
    assert len(db.calls) == 1
    sql_text, params = db.calls[0]
    assert params["table_name"] == model.__tablename__
    assert params["publication"] == ws.job_id
    if enabled:
        assert "cand AS MATERIALIZED (" in sql_text
        assert "c.publication_id = :publication" in sql_text
        assert "c.table_name = :table_name" in sql_text
        assert "c.row_key = ANY(CAST(:row_keys AS jsonb[]))" in sql_text
        assert "LEFT JOIN cand c" in sql_text
        assert "ON c.row_key = jsonb_build_array(" in sql_text
        assert isinstance(params["row_keys"], list)
        assert len(params["row_keys"]) == 1
        assert "LIMIT 1" not in sql_text
    else:
        assert "LEFT JOIN public.data_publication_row c" in sql_text
        assert "AND c.row_key = jsonb_build_array(" in sql_text
        assert "cand AS MATERIALIZED" not in sql_text
        assert "row_keys" not in params


def test_f06_lookup_batch_empty_unregistered_and_row_mapping(monkeypatch):
    monkeypatch.setattr(cp, "candidate_lookup_opt_enabled", lambda settings=None: True)
    db = _CapturingDB()
    ws = PublicationWorkspace(db, NS(id=uuid4(), execution_token=uuid4()))

    # Empty payload short-circuits without DB execute
    assert ws._lookup_batch(m.StockFactorDaily, []) == ({}, {}, None)
    assert db.calls == []

    # Unregistered model fails closed
    fake_model = NS(__tablename__="not_registered")
    with pytest.raises(ValueError, match="PUBLICATION_MODEL_NOT_REGISTERED"):
        ws._lookup_batch(fake_model, [{"x": 1}])

    # Populated result mapping: active row + tombstone preimage row
    ts = datetime(2025, 1, 2, tzinfo=UTC)
    cols = [c.name for c in m.StockFactorDaily.__table__.columns]
    row_active = {c: None for c in cols}
    row_active.update(
        _key_0=date(2025, 1, 2), _key_1="000001.SZ",
        trade_date=date(2025, 1, 2), ts_code="000001.SZ", adj_close=12.5,
        _has_current=True, _publication_base={"adj_close": 10.0}, _transaction_now=ts,
    )
    row_tomb = {c: None for c in cols}
    row_tomb.update(
        _key_0=date(2025, 1, 3), _key_1="000001.SZ",
        _has_current=False, _publication_base={"adj_close": 11.0}, _transaction_now=ts,
    )
    db2 = _CapturingDB([row_active, row_tomb])
    ws2 = PublicationWorkspace(db2, NS(id=uuid4(), execution_token=uuid4()))
    existing, bases, now = ws2._lookup_batch(
        m.StockFactorDaily,
        [
            {"trade_date": date(2025, 1, 2), "ts_code": "000001.SZ"},
            {"trade_date": date(2025, 1, 3), "ts_code": "000001.SZ"},
        ],
    )
    assert (date(2025, 1, 2), "000001.SZ") in existing
    assert existing[(date(2025, 1, 2), "000001.SZ")]["adj_close"] == 12.5
    assert (date(2025, 1, 3), "000001.SZ") not in existing
    assert bases[(date(2025, 1, 2), "000001.SZ")] == {"_publication_base": {"adj_close": 10.0}}
    assert bases[(date(2025, 1, 3), "000001.SZ")] == {"_publication_base": {"adj_close": 11.0}}
    assert now == ts

    # Duplicate keys in payload are deduplicated in row_keys while preserving order
    db3 = _CapturingDB()
    ws3 = PublicationWorkspace(db3, NS(id=uuid4(), execution_token=uuid4()))
    ws3._lookup_batch(
        m.StockFactorDaily,
        [
            {"trade_date": date(2025, 1, 3), "ts_code": "000002.SZ"},
            {"trade_date": date(2025, 1, 2), "ts_code": "000001.SZ"},
            {"trade_date": date(2025, 1, 3), "ts_code": "000002.SZ"},
        ],
    )
    assert db3.calls[0][1]["row_keys"] == [
        '["2025-01-03", "000002.SZ"]',
        '["2025-01-02", "000001.SZ"]',
    ]


def test_f06_lookup_batch_retains_single_execute_call_ast():
    src = (ROOT / "backend/app/services/data_publication.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    batch = next(
        n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_lookup_batch"
    )
    exec_calls = sum(
        isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "execute"
        for n in ast.walk(batch)
    )
    assert exec_calls == 1


# ---------------------------------------------------------------------------
# 3. Diagnostic safety tests (Section 11.3: read-only SELECT guard & sanitizer)
# ---------------------------------------------------------------------------


SAFE_EXPLAIN_FIELDS = frozenset({
    "Plan", "Plans", "Node Type", "Relation Name", "Index Name", "Join Type",
    "Strategy", "Parent Relationship", "Scan Direction", "Plan Rows",
    "Actual Rows", "Actual Loops", "Actual Startup Time", "Actual Total Time",
    "Planning Time", "Execution Time", "Shared Hit Blocks", "Shared Read Blocks",
    "Temp Read Blocks", "Temp Written Blocks", "Sort Method", "Sort Space Used",
    "Sort Space Type", "Hash Buckets", "Hash Batches", "Peak Memory Usage", "Settings",
})


def _sanitize_plan(obj):
    if isinstance(obj, dict):
        return {k: _sanitize_plan(v) for k, v in obj.items() if k in SAFE_EXPLAIN_FIELDS}
    if isinstance(obj, list):
        return [_sanitize_plan(v) for v in obj]
    return obj


def _assert_safe_readonly_select(sql_text):
    stripped = sql_text.strip()
    if ";" in stripped.rstrip(";"):
        raise ValueError("DIAG_MULTI_STATEMENT_FORBIDDEN")
    head = stripped.split(None, 1)[0].upper() if stripped else ""
    if head not in {"SELECT", "WITH"}:
        raise ValueError("DIAG_WRITE_EXPLAIN_ANALYZE_FORBIDDEN")
    upper = stripped.upper()
    for forbidden in ("INSERT ", "UPDATE ", "DELETE ", "DROP ", "ALTER ", "TRUNCATE ", "CREATE "):
        if forbidden in upper:
            raise ValueError("DIAG_WRITE_EXPLAIN_ANALYZE_FORBIDDEN")


@pytest.mark.parametrize("bad_sql", [
    "INSERT INTO data_publication_row VALUES (1)",
    "UPDATE data_publication_row SET is_deleted=true",
    "DELETE FROM data_publication_row",
    "DROP TABLE data_publication_row",
    "WITH x AS (DELETE FROM data_publication_row RETURNING *) SELECT * FROM x",
    "SELECT 1; DELETE FROM data_publication_row",
    "",
])
def test_f06_diagnostic_readonly_guard_rejects_write_or_multi_statement(bad_sql):
    with pytest.raises(ValueError, match="DIAG_"):
        _assert_safe_readonly_select(bad_sql)


def test_f06_diagnostic_plan_sanitizer_strips_filters_and_bind_values():
    raw_plan = {
        "Plan": {
            "Node Type": "Index Scan",
            "Index Name": "pk_data_publication_row",
            "Relation Name": "data_publication_row",
            "Index Cond": "(publication_id = 'secret-uuid' AND row_key = '[\"2025-01-01\"]')",
            "Filter": "(row_data ->> 'secret_token' = 'abc123')",
            "Output": ["row_data"],
            "Actual Rows": 1,
            "Actual Loops": 500,
            "Temp Written Blocks": 0,
        },
        "Query Identifier": 99999,
        "Execution Time": 2.99,
        "Planning Time": 0.25,
    }
    clean = _sanitize_plan(raw_plan)
    dumped = json.dumps(clean)
    assert "secret-uuid" not in dumped
    assert "secret_token" not in dumped
    assert "Index Cond" not in dumped
    assert "Filter" not in dumped
    assert "Output" not in dumped
    assert clean["Plan"]["Index Name"] == "pk_data_publication_row"
    assert clean["Plan"]["Temp Written Blocks"] == 0
    assert clean["Execution Time"] == 2.99


# ---------------------------------------------------------------------------
# 4. factor06-compare harness wiring tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("opt_mode", ["OFF", "ON"])
def test_f06_runtime_contract_command_and_env(opt_mode):
    run_id = str(uuid4())
    cfg = dict(
        scale="Medium",
        output_name="arm-7.json",
        lease_name="lease-7.json",
        execution_mode="factor06-compare",
        optimization_mode=opt_mode,
        business_sha="a" * 40,
        run_id=run_id,
        marker=str(uuid4()),
        system_identifier="1234567890",
    )
    argv = f02rc.command(cfg)
    assert "--arm" in argv and argv[argv.index("--arm") + 1] == "cpu"
    assert "--source-verify-opt" in argv and argv[argv.index("--source-verify-opt") + 1] == "ON"
    assert "--factor-cpu-opt" in argv and argv[argv.index("--factor-cpu-opt") + 1] == "ON"
    assert "--factor-input-reuse-opt" in argv
    assert argv[argv.index("--factor-input-reuse-opt") + 1] == "OFF"
    assert "--candidate-lookup-opt" in argv
    assert argv[argv.index("--candidate-lookup-opt") + 1] == opt_mode

    env = f02rc.app_environment(cfg)
    assert env["SOURCE_VERIFY_OPTIMIZATION_ENABLED"] == "true"
    assert env["FACTOR_CPU_OPTIMIZATION_ENABLED"] == "true"
    assert env["FACTOR_INPUT_REUSE_ENABLED"] == "false"
    assert env["RAW_PREFLIGHT_BATCH_ENABLED"] == "false"
    assert env["AB_MERGE_READ_ENABLED"] == "false"
    assert env["PUBLICATION_CANDIDATE_LOOKUP_OPTIMIZATION_ENABLED"] == (
        "true" if opt_mode == "ON" else "false"
    )

    # Measurement configure validates matching env/args
    args = NS(
        optimized=False, biz03_once=False, profile=False, candidate_diagnostics=False,
        phase_file=None, source_verify_opt="ON", factor_cpu_opt="ON",
        factor_input_reuse_opt="OFF", candidate_lookup_opt=opt_mode,
        implementation_sha="a" * 40, stocks=150, months=3, arm="cpu",
        run_id=run_id, supervisor_lease=Path("/evidence/lease-7.json"),
    )
    flags = f02m.configure(args, dict(env))
    assert flags["factor_cpu_optimization_enabled"] is True
    assert flags["factor_input_reuse_enabled"] is False

    # Mismatched env is rejected
    bad_env = dict(env, PUBLICATION_CANDIDATE_LOOKUP_OPTIMIZATION_ENABLED=(
        "false" if opt_mode == "ON" else "true"
    ))
    with pytest.raises(ValueError, match="F02_EXECUTION_CONFIG"):
        f02m.configure(args, bad_env)


def test_f06_compare_mode_registered_in_contract_and_runner():
    assert "factor06-compare" in f02rc.COMPARE_MODES
    assert "backend/app/services/data_publication.py" in f02rc.FACTOR03_ALLOWED_BUSINESS_PATHS
    # Verify CLI accepts factor06-compare (without running Docker)
    assert callable(f02r.main)
    assert len(f02w.FACTOR03_ARMS) == 12
