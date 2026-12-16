"""Unit tests for FACTOR-08 recalculation latency optimizations (B1/B2/B3), v4 policy, harness."""

from copy import deepcopy
from datetime import date, timedelta
from types import SimpleNamespace as NS
from uuid import uuid4

import numpy as np
import pandas as pd
import pytest
from app.core.config import Settings
from app.services import calculation_policy as cp
from app.services.factors import engine as fe
from app.services.opportunity import engine as oe
from app.services.trend import engine as te

from scripts import factor02_measurement as f02m
from scripts import factor02_runtime_contract as f02rc


def _src(digest="a" * 64):
    return dict(source_sha256=digest, commit_sha="1" * 40, worktree="CLEAN")


def _settings(*, source_opt=False, lookup_opt=False, recalc_opt=False, cpu_opt=False):
    return NS(
        factor_input_reuse_enabled=False,
        raw_preflight_batch_enabled=False,
        factor_cpu_optimization_enabled=cpu_opt,
        source_verify_optimization_enabled=source_opt,
        publication_candidate_lookup_optimization_enabled=lookup_opt,
        recalculation_latency_optimization_enabled=recalc_opt,
    )


# ---------------------------------------------------------------------------
# 1. Default config & ExecutionPolicy v4 persistence / v1-v3 compatibility
# ---------------------------------------------------------------------------


def test_f08_production_default_switch_is_false():
    s = Settings(_env_file=None)
    assert s.recalculation_latency_optimization_enabled is False


@pytest.mark.parametrize("recalc_opt", [False, True])
def test_f08_new_job_persists_recalc_opt_in_v4_and_child_inherits(recalc_opt):
    s = _settings(source_opt=True, cpu_opt=True, recalc_opt=recalc_opt)
    root = NS(id=uuid4(), job_metadata={})
    parent = cp.ExecutionPolicy.freeze(root, s, source=_src())

    rec = root.job_metadata["calculation_execution"]
    assert rec["schema_version"] == cp.EXECUTION_SCHEMA_V4
    assert rec["recalculation_latency_optimization_enabled"] is recalc_opt
    assert parent._recalc_latency_optimized is recalc_opt

    child = NS(id=uuid4(), job_metadata={})
    child_policy = cp.ExecutionPolicy.freeze(child, s, source=_src(), parent=parent)
    assert child_policy.record["root_job_id"] == str(root.id)
    assert child_policy.record["recalculation_latency_optimization_enabled"] is recalc_opt


def test_f08_mid_run_switch_drift_detected_and_sticky():
    s = _settings(source_opt=True, cpu_opt=True, recalc_opt=False)
    job = NS(id=uuid4(), job_metadata={})
    policy = cp.ExecutionPolicy.freeze(job, s, source=_src())
    tok = cp.active_policy.set(policy)
    try:
        assert cp.recalc_latency_opt_enabled(s) is False
        s.recalculation_latency_optimization_enabled = True
        with pytest.raises(cp.PolicyChanged) as caught:
            cp.recalc_latency_opt_enabled(s)
        assert caught.value.reason == "OPTIMIZATION_FLAGS_CHANGED"
        s.recalculation_latency_optimization_enabled = False
        with pytest.raises(cp.PolicyChanged) as sticky:
            policy.guard(s)
        assert sticky.value.reason == "OPTIMIZATION_FLAGS_CHANGED"
    finally:
        cp.active_policy.reset(tok)


@pytest.mark.parametrize("recalc_opt", [False, True])
def test_f08_worker_restart_accepts_matching_v4_and_rejects_mismatch(recalc_opt):
    job = NS(id=uuid4(), job_metadata={})
    first = cp.ExecutionPolicy.freeze(
        job, _settings(source_opt=True, cpu_opt=True, recalc_opt=recalc_opt), source=_src()
    )
    frozen = deepcopy(job.job_metadata["calculation_execution"])
    resumed = cp.ExecutionPolicy.freeze(
        job, _settings(source_opt=True, cpu_opt=True, recalc_opt=recalc_opt), source=_src()
    )
    assert resumed.record == first.record == frozen
    with pytest.raises(cp.PolicyChanged) as caught:
        cp.ExecutionPolicy.freeze(
            job,
            _settings(source_opt=True, cpu_opt=True, recalc_opt=not recalc_opt),
            source=_src(),
        )
    assert caught.value.reason == "JOB_FROZEN_IDENTITY_MISMATCH"
    assert job.job_metadata["calculation_execution"] == frozen


def test_f08_historical_v1_v2_v3_compatibility_and_non_bool_rejected():
    job_id = uuid4()
    v1 = dict(
        schema_version=cp.EXECUTION_SCHEMA_V1,
        job_id=str(job_id),
        root_job_id=str(job_id),
        flags=dict.fromkeys(cp.FLAGS, False),
        source=_src(),
        commit_status="LOCAL_HEAD_WITH_ACTUAL_SOURCE_DIGEST",
        request={},
    )
    v2 = {**deepcopy(v1), "schema_version": cp.EXECUTION_SCHEMA_V2,
          "source_verify_optimization_enabled": True}
    v3 = {**deepcopy(v2), "schema_version": cp.EXECUTION_SCHEMA_V3,
          "publication_candidate_lookup_optimization_enabled": False}

    # v3 accepted under recalc_opt=False without mutating metadata
    j_v3_ok = NS(id=job_id, job_metadata={"calculation_execution": deepcopy(v3)})
    resumed = cp.ExecutionPolicy.freeze(
        j_v3_ok, _settings(source_opt=True, lookup_opt=False, recalc_opt=False), source=_src()
    )
    assert resumed.record == v3
    assert "recalculation_latency_optimization_enabled" not in resumed.record

    # v1/v2/v3 rejected under recalc_opt=True
    for rec, s_opt in ((v1, False), (v2, True), (v3, True)):
        j_on = NS(id=job_id, job_metadata={"calculation_execution": deepcopy(rec)})
        with pytest.raises(cp.PolicyChanged) as caught:
            cp.ExecutionPolicy.freeze(
                j_on, _settings(source_opt=s_opt, recalc_opt=True), source=_src()
            )
        assert caught.value.reason == "JOB_FROZEN_IDENTITY_MISMATCH"

    # Non-bool rejected
    with pytest.raises(ValueError, match="CALCULATION_POLICY_INVALID"):
        cp.recalc_latency_opt_enabled(_settings(recalc_opt="true"))


# ---------------------------------------------------------------------------
# 2. B1 (Factors): exact equivalence + window call count assertion
# ---------------------------------------------------------------------------


def _adversarial_factor_inputs():
    days = [
        date(2023, 12, 1) + timedelta(days=i)
        for i in range(420)
        if (date(2023, 12, 1) + timedelta(days=i)).weekday() < 5
    ]
    rng = np.random.default_rng(20261216)
    rows_sd, rows_af, rows_ts = [], [], []
    # 4 stocks with varying history lengths, suspensions, ST, NaN, adj changes, 0/neg
    configs = [
        ("000001.SZ", days, False),
        ("000002.SZ", days[200:], False),  # short history (edge 59/60/61)
        ("000003.SZ", [d for i, d in enumerate(days) if i % 11 != 0], True),  # gaps + ST
        ("000004.SZ", days[-59:], False),  # strictly < 60 rows
    ]
    for code, sdays, is_st in configs:
        p = 10.0
        for idx, d in enumerate(sdays):
            p = max(0.5, p * float(np.exp(rng.normal(0.001, 0.03))))
            c_val = np.nan if (code == "000001.SZ" and idx == 120) else p
            rows_sd.append(dict(
                ts_code=code, trade_date=d, open=c_val,
                high=c_val * 1.03 if not np.isnan(c_val) else np.nan,
                low=c_val * 0.97 if not np.isnan(c_val) else np.nan,
                close=c_val, vol=1e6, amount=1e7 * (0.5 + idx % 4),
            ))
            rows_af.append(
                dict(ts_code=code, trade_date=d, adj_factor=1.0 + (0.2 if idx > 90 else 0))
            )
            rows_ts.append(dict(
                ts_code=code, trade_date=d, is_active=True,
                is_suspended=(idx % 29 == 0), is_st=is_st, st_status_unknown=False,
            ))
    # Interleave order intentionally
    sd = pd.DataFrame(rows_sd).sample(frac=1.0, random_state=7).reset_index(drop=True)
    af = pd.DataFrame(rows_af)
    ts = pd.DataFrame(rows_ts)
    sb = pd.DataFrame([
        dict(ts_code=c, list_date=date(2015, 1, 1), delist_date=None, name=c)
        for c, _, _ in configs
    ])
    idf = pd.DataFrame({
        "ts_code": ["000300.SH"] * len(days),
        "trade_date": days,
        "close": np.linspace(3400.0, 3900.0, len(days)),
    })
    return sd, af, sb, idf, ts, days


def test_f08_b1_factors_exact_equivalence_and_window_call_count(monkeypatch):
    sd, af, sb, idf, ts, days = _adversarial_factor_inputs()
    cfg = fe.FactorConfig()
    req_start, req_end = days[-10], days[-1]

    off_calls = 0
    orig_kernel = fe._max_drawdown_array

    def count_off(arr):
        nonlocal off_calls
        off_calls += 1
        return orig_kernel(arr)

    monkeypatch.setattr(fe, "_max_drawdown_array", count_off)
    out_off = fe.calculate_stock_factors(
        sd, af, sb, idf, "000300.SH", req_start, req_end, cfg,
        trade_status=ts, optimize_cpu=True, optimize_latency=False,
    )

    on_calls = 0

    def count_on(arr):
        nonlocal on_calls
        on_calls += 1
        return orig_kernel(arr)

    monkeypatch.setattr(fe, "_max_drawdown_array", count_on)
    out_on = fe.calculate_stock_factors(
        sd, af, sb, idf, "000300.SH", req_start, req_end, cfg,
        trade_status=ts, optimize_cpu=True, optimize_latency=True,
    )

    pd.testing.assert_frame_equal(out_off, out_on, check_exact=True)
    # Only stocks with >=60 non-NaN history rows in [req_start, req_end] compute windows
    assert on_calls > 0
    assert on_calls < off_calls * 0.15

    # Empty output range produces identical empty DataFrame with 0 window calls
    empty_off = fe.calculate_stock_factors(
        sd, af, sb, idf, "000300.SH", date(2030, 1, 1), date(2030, 1, 5), cfg,
        trade_status=ts, optimize_cpu=True, optimize_latency=False,
    )
    on_calls = 0
    empty_on = fe.calculate_stock_factors(
        sd, af, sb, idf, "000300.SH", date(2030, 1, 1), date(2030, 1, 5), cfg,
        trade_status=ts, optimize_cpu=True, optimize_latency=True,
    )
    pd.testing.assert_frame_equal(empty_off, empty_on, check_exact=True)
    assert on_calls == 0


# ---------------------------------------------------------------------------
# 3. B2 (Opportunity) & B3 (Trend): adversarial exact equivalence
# ---------------------------------------------------------------------------


def test_f08_b2_b3_trend_and_opportunity_exact_equivalence():
    sd, af, sb, idf, ts, days = _adversarial_factor_inputs()
    f_cfg = fe.FactorConfig()
    t_cfg = te.TrendConfig()
    o_cfg = oe.OpportunityConfig.from_dict({})
    factors = fe.calculate_stock_factors(
        sd, af, sb, idf, "000300.SH", days[60], days[-1], f_cfg,
        trade_status=ts, optimize_cpu=True, optimize_latency=True,
    )
    # Inject tied / boundary amount_ratio20 values (0.0, 0.8, 1.0, 1.2, 1.5, 2.0, NaN)
    if len(factors) >= 7:
        factors = factors.copy()
        factors.iloc[:7, factors.columns.get_loc("amount_ratio20")] = [
            0.0, 0.8, 1.0, 1.2, 1.5, 2.0, np.nan
        ]
    mkt = pd.DataFrame({"trade_date": sorted(factors["trade_date"].unique()), "market_score": 65.0})
    emp = pd.DataFrame()
    req_start, req_end = days[-25], days[-1]

    # B3 Trend equivalence
    tr_off = te.calculate_stock_states(
        factors, mkt, emp, emp, emp, req_start, req_end, t_cfg, optimize_latency=False
    )
    tr_on = te.calculate_stock_states(
        factors, mkt, emp, emp, emp, req_start, req_end, t_cfg, optimize_latency=True
    )
    pd.testing.assert_frame_equal(tr_off, tr_on, check_exact=True)

    # Empty output equivalence for Trend
    tr_e_off = te.calculate_stock_states(
        factors, mkt, emp, emp, emp, date(2030, 1, 1), date(2030, 1, 2), t_cfg,
        optimize_latency=False,
    )
    tr_e_on = te.calculate_stock_states(
        factors, mkt, emp, emp, emp, date(2030, 1, 1), date(2030, 1, 2), t_cfg,
        optimize_latency=True,
    )
    pd.testing.assert_frame_equal(tr_e_off, tr_e_on, check_exact=True)

    # B2 Opportunity equivalence (including empty output range)
    st_all = te.calculate_stock_states(
        factors, mkt, emp, emp, emp, days[60], days[-1], t_cfg, optimize_latency=True
    )[[
        "trade_date", "ts_code", "state", "previous_state", "state_day_count",
        "right_side_score", "trend_score",
    ]].copy()
    op_off = oe.calculate_opportunities(
        factors, st_all, mkt, emp, emp, emp, emp, emp,
        req_start, req_end, "v1.0", o_cfg, optimize_latency=False,
    )
    op_on = oe.calculate_opportunities(
        factors, st_all, mkt, emp, emp, emp, emp, emp,
        req_start, req_end, "v1.0", o_cfg, optimize_latency=True,
    )
    pd.testing.assert_frame_equal(op_off, op_on, check_exact=True)

    op_e_off = oe.calculate_opportunities(
        factors, st_all, mkt, emp, emp, emp, emp, emp,
        date(2030, 1, 1), date(2030, 1, 2), "v1.0", o_cfg, optimize_latency=False,
    )
    op_e_on = oe.calculate_opportunities(
        factors, st_all, mkt, emp, emp, emp, emp, emp,
        date(2030, 1, 1), date(2030, 1, 2), "v1.0", o_cfg, optimize_latency=True,
    )
    assert list(op_e_off.columns) == list(op_e_on.columns)
    assert op_e_off.empty and op_e_on.empty


# ---------------------------------------------------------------------------
# 4. factor08-compare harness wiring
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("opt_mode", ["OFF", "ON"])
def test_f08_runtime_contract_command_env_and_configure(opt_mode):
    run_id = str(uuid4())
    cfg = dict(
        scale="Medium",
        output_name="arm-7.json",
        lease_name="lease-7.json",
        execution_mode="factor08-compare",
        optimization_mode=opt_mode,
        business_sha="a" * 40,
        run_id=run_id,
        marker=str(uuid4()),
        system_identifier="1234567890",
    )
    assert "factor08-compare" in f02rc.COMPARE_MODES
    argv = f02rc.command(cfg)
    assert argv[argv.index("--arm") + 1] == "cpu"
    assert argv[argv.index("--source-verify-opt") + 1] == "ON"
    assert argv[argv.index("--factor-cpu-opt") + 1] == "ON"
    assert argv[argv.index("--factor-input-reuse-opt") + 1] == "OFF"
    assert argv[argv.index("--candidate-lookup-opt") + 1] == "OFF"
    assert argv[argv.index("--recalc-latency-opt") + 1] == opt_mode

    env = f02rc.app_environment(cfg)
    assert env["SOURCE_VERIFY_OPTIMIZATION_ENABLED"] == "true"
    assert env["FACTOR_CPU_OPTIMIZATION_ENABLED"] == "true"
    assert env["FACTOR_INPUT_REUSE_ENABLED"] == "false"
    assert env["PUBLICATION_CANDIDATE_LOOKUP_OPTIMIZATION_ENABLED"] == "false"
    assert env["RECALCULATION_LATENCY_OPTIMIZATION_ENABLED"] == (
        "true" if opt_mode == "ON" else "false"
    )

    args = NS(
        optimized=False, biz03_once=False, profile=False, candidate_diagnostics=False,
        phase_file=None, source_verify_opt="ON", factor_cpu_opt="ON",
        factor_input_reuse_opt="OFF", candidate_lookup_opt="OFF", recalc_latency_opt=opt_mode,
        implementation_sha="a" * 40, stocks=150, months=3, arm="cpu",
        run_id=run_id, supervisor_lease=f02rc.Path("/evidence/lease-7.json"),
    )
    flags = f02m.configure(args, dict(env))
    assert flags["factor_cpu_optimization_enabled"] is True

    bad_env = dict(
        env,
        RECALCULATION_LATENCY_OPTIMIZATION_ENABLED=("false" if opt_mode == "ON" else "true"),
    )
    with pytest.raises(ValueError, match="F02_EXECUTION_CONFIG"):
        f02m.configure(args, bad_env)
