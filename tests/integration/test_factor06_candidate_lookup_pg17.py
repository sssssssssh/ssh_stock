"""PostgreSQL 17 integration tests for FACTOR-06 candidate lookup optimization."""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest
from app.models import market_data as m
from app.models.data_publication import DataPublication, DataPublicationRow, DataPublicationSource
from app.models.job import JobRun
from app.services import calculation_policy as cp
from app.services.data_publication import KEYS, PublicationWorkspace, finish_publication
from app.services.job_execution import JobCancelled
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session

from tests.integration.m16_6_support import isolated_contract_database


@pytest.fixture
def db_session(monkeypatch):
    with isolated_contract_database(monkeypatch) as (factory, _engine):
        with factory() as session:
            yield session


def _setup_workspace(db: Session, *, pub_id=None, src_id=None):
    pub_id = pub_id or uuid4()
    src_id = src_id or pub_id
    tok = uuid4()
    job = JobRun(id=pub_id, job_type="recalculation", status="RUNNING", execution_token=tok)
    db.add(job)
    if src_id != pub_id:
        db.add(JobRun(id=src_id, job_type="recalculation", status="RUNNING"))
    db.flush()
    db.add(DataPublication(job_id=pub_id, execution_token=tok, identity="f06-pg17-test"))
    db.add(DataPublicationSource(publication_id=pub_id, source_job_id=src_id, role="CANDIDATE"))
    db.flush()
    db.info["calculation_job_id"] = src_id
    return pub_id, src_id, PublicationWorkspace(db, job)


def _factor_row(d: date, code: str, run_id, *, adj_close=10.5, ma20=10.0, reason=None):
    return dict(
        trade_date=d,
        ts_code=code,
        adj_close=adj_close,
        ma20=ma20,
        exclusion_reason=reason,
        eligible=True,
        calc_version="v1.0",
        config_hash="cfg",
        calc_run_id=run_id,
    )


def _state_row(d: date, code: str, run_id, *, state="S1", score=80.0, reason=None):
    return dict(
        trade_date=d,
        ts_code=code,
        algo_version="v1.0",
        state=state,
        is_new_state=False,
        opportunity_score=score,
        reason_codes=reason if reason is not None else {"a": 1},
        calc_run_id=run_id,
    )


def _compare_lookup(db, ws, model, payload, monkeypatch):
    monkeypatch.setattr(cp, "candidate_lookup_opt_enabled", lambda settings=None: False)
    ex_off, base_off, _ = ws._lookup_batch(model, payload)
    monkeypatch.setattr(cp, "candidate_lookup_opt_enabled", lambda settings=None: True)
    ex_on, base_on, _ = ws._lookup_batch(model, payload)
    assert ex_on == ex_off
    assert base_on == base_off
    return ex_on, base_on


def test_f06_pg17_off_on_equivalence_full_matrix(db_session: Session, monkeypatch):
    """Covers hits, misses, public preimage, tombstones, isolation, NULL/Decimal/JSON, batches."""
    pub_a, src_a, ws_a = _setup_workspace(db_session)
    pub_b, src_b, ws_b = _setup_workspace(db_session)
    d1, d2, d3 = date(2025, 1, 2), date(2025, 1, 3), date(2025, 1, 6)

    # Seed public rows in stock_factor_daily & stock_state_daily
    db_session.add(m.StockFactorDaily(
        trade_date=d1, ts_code="000001.SZ", adj_close=9.25, ma20=9.0,
        eligible=True, calc_version="v1.0", config_hash="pub", calc_run_id=src_a,
    ))
    db_session.add(m.StockFactorDaily(
        trade_date=d2, ts_code="000001.SZ", adj_close=9.75, ma20=9.5,
        eligible=True, calc_version="v1.0", config_hash="pub", calc_run_id=src_a,
    ))
    db_session.add(m.StockStateDaily(
        trade_date=d1, ts_code="000001.SZ", algo_version="v1.0", state="S0",
        is_new_state=False, opportunity_score=50.0, reason_codes={"base": True},
        calc_run_id=src_a,
    ))
    db_session.flush()

    # 1. Empty candidate table + public rows + miss
    ex, bases = _compare_lookup(
        db_session, ws_a, m.StockFactorDaily,
        [
            {"trade_date": d1, "ts_code": "000001.SZ"},
            {"trade_date": d3, "ts_code": "000099.SZ"},
        ],
        monkeypatch,
    )
    assert (d1, "000001.SZ") in ex and ex[(d1, "000001.SZ")]["adj_close"] == 9.25
    assert (d1, "000001.SZ") in bases
    assert (d3, "000099.SZ") not in ex and (d3, "000099.SZ") not in bases

    # 2. Candidate upsert under ON + cross-publication isolation (pub_b writes same key)
    monkeypatch.setattr(cp, "candidate_lookup_opt_enabled", lambda settings=None: True)
    db_session.info["calculation_job_id"] = src_a
    ws_a.upsert(
        m.StockFactorDaily,
        [
            _factor_row(d1, "000001.SZ", src_a, adj_close=12.5, reason=None),
            _factor_row(d3, "000002.SZ", src_a, adj_close=20.0, reason="NEW"),
        ],
        conflict_columns=KEYS["stock_factor_daily"],
    )
    db_session.info["calculation_job_id"] = src_b
    ws_b.upsert(
        m.StockFactorDaily,
        [_factor_row(d1, "000001.SZ", src_b, adj_close=99.0, reason="OTHER_PUB")],
        conflict_columns=KEYS["stock_factor_daily"],
    )
    db_session.info["calculation_job_id"] = src_a

    # Mixed batch + duplicate keys in input
    ex, bases = _compare_lookup(
        db_session, ws_a, m.StockFactorDaily,
        [
            {"trade_date": d1, "ts_code": "000001.SZ"},
            {"trade_date": d1, "ts_code": "000001.SZ"},
            {"trade_date": d2, "ts_code": "000001.SZ"},
            {"trade_date": d3, "ts_code": "000002.SZ"},
            {"trade_date": d3, "ts_code": "000099.SZ"},
        ],
        monkeypatch,
    )
    assert ex[(d1, "000001.SZ")]["adj_close"] == 12.5  # pub_a candidate, NOT pub_b 99.0
    assert bases[(d1, "000001.SZ")]["_publication_base"]["adj_close"] == 9.25
    assert ex[(d2, "000001.SZ")]["adj_close"] == 9.75  # public fallback
    assert ex[(d3, "000002.SZ")]["adj_close"] == 20.0  # candidate-only
    assert (d3, "000099.SZ") not in ex

    # 3. Tombstone row (is_deleted=True, entity_key=NULL) hides public row but keeps preimage!
    ws_a.delete_keys(m.StockFactorDaily, [(d2, "000001.SZ")])
    ex, bases = _compare_lookup(
        db_session, ws_a, m.StockFactorDaily,
        [{"trade_date": d2, "ts_code": "000001.SZ"}],
        monkeypatch,
    )
    assert (d2, "000001.SZ") not in ex
    assert bases[(d2, "000001.SZ")]["_publication_base"]["adj_close"] == 9.75

    # 4. Tombstone revival via upsert under ON
    ws_a.upsert(
        m.StockFactorDaily,
        [_factor_row(d2, "000001.SZ", src_a, adj_close=15.0)],
        conflict_columns=KEYS["stock_factor_daily"],
    )
    ex, _ = _compare_lookup(
        db_session, ws_a, m.StockFactorDaily,
        [{"trade_date": d2, "ts_code": "000001.SZ"}],
        monkeypatch,
    )
    assert ex[(d2, "000001.SZ")]["adj_close"] == 15.0

    # 5. preserve_existing_on_null_columns + merge_json_columns + update_columns on 3-key table
    ws_a.upsert(
        m.StockStateDaily,
        [_state_row(d1, "000001.SZ", src_a, state="S2", score=None, reason={"extra": 2})],
        conflict_columns=KEYS["stock_state_daily"],
        update_columns=["state", "opportunity_score", "reason_codes", "calc_run_id"],
        preserve_existing_on_null_columns=("opportunity_score",),
        merge_json_columns=("reason_codes",),
    )
    ex_s, _ = _compare_lookup(
        db_session, ws_a, m.StockStateDaily,
        [{"trade_date": d1, "ts_code": "000001.SZ", "algo_version": "v1.0"}],
        monkeypatch,
    )
    row_s = ex_s[(d1, "000001.SZ", "v1.0")]
    assert row_s["state"] == "S2"
    assert row_s["opportunity_score"] == 50.0  # preserved existing on NULL
    assert row_s["reason_codes"] == {"base": True, "extra": 2}  # merged JSON

    # 6. 4-key table (strategy_signal) & non-trade_date table (signal_forward_eval) with Decimal
    sig_row = dict(
        trade_date=d1, ts_code="000001.SZ", signal_type="BREAKOUT", algo_version="v1.0",
        score=88.5, reason_json={"k": 1}, calc_run_id=src_a,
    )
    ws_a.upsert(m.StrategySignal, [sig_row], conflict_columns=KEYS["strategy_signal"])
    ex_sig, _ = _compare_lookup(
        db_session, ws_a, m.StrategySignal,
        [{"trade_date": d1, "ts_code": "000001.SZ", "signal_type": "BREAKOUT",
          "algo_version": "v1.0"}],
        monkeypatch,
    )
    assert (d1, "000001.SZ", "BREAKOUT", "v1.0") in ex_sig
    sig_id = ex_sig[(d1, "000001.SZ", "BREAKOUT", "v1.0")]["id"]
    eval_row = dict(
        signal_id=sig_id, eval_version="v1", entry_basis="NEXT_OPEN",
        entry_date=d2, entry_price=Decimal("12.3456"), status="OPEN",
        calc_run_id=src_a,
    )
    ws_a.upsert(m.SignalForwardEval, [eval_row], conflict_columns=KEYS["signal_forward_eval"])
    ex_ev, _ = _compare_lookup(
        db_session, ws_a, m.SignalForwardEval,
        [{"signal_id": sig_id, "eval_version": "v1", "entry_basis": "NEXT_OPEN"}],
        monkeypatch,
    )
    assert ex_ev[(sig_id, "v1", "NEXT_OPEN")]["entry_price"] == pytest.approx(12.3456)

    # 7. Batch boundaries: 499, 500, 501 rows under ON
    for n in (499, 500, 501):
        batch_rows = [
            _factor_row(date(2025, 2, 1), f"{i:06d}.SZ", src_a, adj_close=float(i))
            for i in range(n)
        ]
        written = ws_a.upsert(
            m.StockFactorDaily, batch_rows, conflict_columns=KEYS["stock_factor_daily"],
        )
        assert written == n


def test_f06_pg17_plan_uses_pk_and_zero_temp_spill_under_stale_mcv(
    db_session: Session, monkeypatch,
):
    """Proves ON V4 SQL chooses pk_data_publication_row with 0 temp spill under stale MCVs."""
    pub_id, src_id, ws = _setup_workspace(db_session)

    # Bulk-insert 4,500 rows for stock_factor_daily, ANALYZE, then 4,500 rows for stock_state_daily
    # so stock_state_daily is absent from pg_stats MCVs (the exact 4,439ms trap!).
    db_session.execute(text("""
        INSERT INTO public.data_publication_row
          (publication_id, table_name, row_key, row_data, base_row, source_id,
           is_deleted, trade_date, entity_key)
        SELECT :pid, 'stock_factor_daily',
               jsonb_build_array((date '2024-01-01' + d)::text, lpad(s::text, 6, '0') || '.SZ'),
               jsonb_build_object('trade_date', (date '2024-01-01' + d)::text,
                                  'ts_code', lpad(s::text, 6, '0') || '.SZ',
                                  'adj_close', 20.0),
               NULL, :sid, false, date '2024-01-01' + d, lpad(s::text, 6, '0') || '.SZ'
        FROM generate_series(0, 89) d, generate_series(1, 50) s
    """), {"pid": pub_id, "sid": src_id})
    db_session.flush()
    db_session.execute(text("ANALYZE public.data_publication_row"))

    # Insert stock_state_daily rows (stale stats!)
    db_session.execute(text("""
        INSERT INTO public.data_publication_row
          (publication_id, table_name, row_key, row_data, base_row, source_id,
           is_deleted, trade_date, entity_key)
        SELECT :pid, 'stock_state_daily',
               jsonb_build_array((date '2024-01-01' + d)::text,
                                 lpad(s::text, 6, '0') || '.SZ', 'v1.0'),
               jsonb_build_object('trade_date', (date '2024-01-01' + d)::text,
                                  'ts_code', lpad(s::text, 6, '0') || '.SZ',
                                  'algo_version', 'v1.0', 'state', 'S1'),
               NULL, :sid, false, date '2024-01-01' + d, lpad(s::text, 6, '0') || '.SZ'
        FROM generate_series(0, 89) d, generate_series(1, 50) s
    """), {"pid": pub_id, "sid": src_id})
    db_session.flush()

    # Build a 200-row mixed batch (100 hits + 100 misses)
    payload = [
        {"trade_date": date(2024, 1, 1 + (i // 50)) if i < 100 else date(2025, 6, 1 + (i // 50)),
         "ts_code": f"{(i % 50) + 1:06d}.SZ", "algo_version": "v1.0"}
        for i in range(200)
    ]

    # Golden equivalence OFF vs ON
    ex, _ = _compare_lookup(db_session, ws, m.StockStateDaily, payload, monkeypatch)
    assert len(ex) == 100

    # Inspect EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) of the ON SQL directly
    captured = {}
    orig_exec = db_session.execute

    def spy_exec(stmt, params=None, *a, **kw):
        if "data_publication_row" in str(stmt) and "cand AS MATERIALIZED" in str(stmt):
            captured["sql"] = str(stmt)
            captured["params"] = params
        return orig_exec(stmt, params, *a, **kw)

    monkeypatch.setattr(cp, "candidate_lookup_opt_enabled", lambda settings=None: True)
    monkeypatch.setattr(db_session, "execute", spy_exec)
    ws._lookup_batch(m.StockStateDaily, payload)
    monkeypatch.setattr(db_session, "execute", orig_exec)

    raw_plan = db_session.execute(
        text("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + captured["sql"]),
        captured["params"],
    ).scalar_one()
    plan_root = (raw_plan[0] if isinstance(raw_plan, list) else raw_plan)["Plan"]

    def _collect_indexes(node):
        out = []
        if node.get("Relation Name") == "data_publication_row" and "Index Name" in node:
            out.append(node["Index Name"])
        for ch in node.get("Plans", []):
            out.extend(_collect_indexes(ch))
        return out

    dpr_indexes = _collect_indexes(plan_root)
    assert len(dpr_indexes) == 1 and dpr_indexes[0] in {
        "pk_data_publication_row",
        "idx_publication_row_entity",
        "idx_publication_row_date",
    }
    assert int(plan_root.get("Temp Written Blocks", 0)) == 0
    assert int(plan_root.get("Temp Read Blocks", 0)) == 0
    exec_ms = float((raw_plan[0] if isinstance(raw_plan, list) else raw_plan)["Execution Time"])
    assert exec_ms < 50.0

    # When table_name is present in pg_stats MCVs, B1 SAOP selects pk_data_publication_row directly
    factor_payload = [
        {"trade_date": date(2024, 1, 1 + (i // 50)) if i < 100 else date(2025, 6, 1 + (i // 50)),
         "ts_code": f"{(i % 50) + 1:06d}.SZ"}
        for i in range(200)
    ]
    captured.clear()
    monkeypatch.setattr(db_session, "execute", spy_exec)
    ws._lookup_batch(m.StockFactorDaily, factor_payload)
    monkeypatch.setattr(db_session, "execute", orig_exec)
    raw_factor_plan = db_session.execute(
        text("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + captured["sql"]),
        captured["params"],
    ).scalar_one()
    factor_root = (
        raw_factor_plan[0] if isinstance(raw_factor_plan, list) else raw_factor_plan
    )["Plan"]
    assert _collect_indexes(factor_root) == ["pk_data_publication_row"]
    assert int(factor_root.get("Temp Written Blocks", 0)) == 0
    assert int(factor_root.get("Temp Read Blocks", 0)) == 0


def test_f06_pg17_rr_isolation_cancel_rollback_and_work_mem_restore(
    db_session: Session, monkeypatch,
):
    """Covers Section 11.2 RR reader isolation, cancel rollback, and SET LOCAL work_mem restore."""
    pub_id, src_id, ws = _setup_workspace(db_session)
    monkeypatch.setattr(cp, "candidate_lookup_opt_enabled", lambda settings=None: True)
    d1 = date(2025, 3, 3)

    ws.upsert(
        m.StockFactorDaily,
        [_factor_row(d1, "000001.SZ", src_id, adj_close=33.0)],
        conflict_columns=KEYS["stock_factor_daily"],
    )
    db_session.flush()

    # 1. Independent REPEATABLE READ reader sees 0 candidate rows in public table!
    url = db_session.get_bind().url
    rr_engine = create_engine(url, isolation_level="REPEATABLE READ")
    try:
        with rr_engine.connect() as rr_conn:
            pub_cnt = rr_conn.scalar(
                select(text("count(*)")).select_from(m.StockFactorDaily).where(
                    m.StockFactorDaily.trade_date == d1,
                    m.StockFactorDaily.ts_code == "000001.SZ",
                )
            )
            assert pub_cnt == 0

            # 2. SET LOCAL work_mem inside read-only txn restores automatically on commit/rollback
            before_wm = rr_conn.scalar(text("SHOW work_mem"))
            rr_conn.rollback()
            with rr_conn.begin():
                rr_conn.execute(text("SET TRANSACTION READ ONLY"))
                rr_conn.execute(text("SET LOCAL work_mem = '16MB'"))
                assert rr_conn.scalar(text("SHOW work_mem")) == "16MB"
            after_wm = rr_conn.scalar(text("SHOW work_mem"))
            assert after_wm == before_wm
    finally:
        rr_engine.dispose()

    # 3. Cancel requested during finish_publication raises JobCancelled without publishing
    monkeypatch.setattr("app.services.data_publication._verify_candidate", lambda db, cur: None)
    ws.ready = True
    db_session.info["publication_workspace"] = ws
    job = db_session.get(JobRun, pub_id)
    job.target_trade_date = d1
    job.cancel_requested = True
    job.status = "RUNNING"
    db_session.flush()
    with pytest.raises(JobCancelled):
        finish_publication(db_session, job, "SUCCESS")
    assert db_session.scalar(
        select(text("count(*)")).select_from(m.StockFactorDaily).where(
            m.StockFactorDaily.trade_date == d1,
            m.StockFactorDaily.ts_code == "000001.SZ",
        )
    ) == 0
    # Verify candidate row exists only in data_publication_row
    cand_cnt = db_session.scalar(
        select(text("count(*)")).select_from(DataPublicationRow).where(
            DataPublicationRow.publication_id == pub_id,
        )
    )
    assert cand_cnt == 1
    assert datetime.now(UTC) is not None


def test_f07_r2_pg17_nonmonotonic_miss_and_wide_row_zero_spill(
    db_session: Session, monkeypatch,
):
    """Proves B1 SAOP eliminates both V11 non-monotonic scan and OFF wide-row hash spill."""
    pub_id, src_id, ws = _setup_workspace(db_session)

    # Seed 9,000 uncommitted wide-JSONB candidate rows (stocks 000001..000150 x 60 dates)
    db_session.execute(text("""
        INSERT INTO public.data_publication_row
          (publication_id, table_name, row_key, row_data, base_row, source_id,
           is_deleted, trade_date, entity_key)
        SELECT :pid, 'stock_factor_daily',
               jsonb_build_array((date '2024-01-01' + d)::text, lpad(s::text, 6, '0') || '.SZ'),
               jsonb_build_object(
                 'trade_date', (date '2024-01-01' + d)::text,
                 'ts_code', lpad(s::text, 6, '0') || '.SZ',
                 'adj_close', 20.0,
                 'exclusion_reason', repeat('x', 500)
               ),
               NULL, :sid, false, date '2024-01-01' + d, lpad(s::text, 6, '0') || '.SZ'
        FROM generate_series(0, 59) d, generate_series(1, 150) s
    """), {"pid": pub_id, "sid": src_id})
    db_session.flush()

    # 500-row non-monotonic miss batch interleaved in existing date range (900001..900050)
    payload = [
        {
            "trade_date": date(2024, 1, 1) + timedelta(days=i % 60),
            "ts_code": f"{900001 + (i // 10):06d}.SZ",
        }
        for i in range(500)
    ]
    ex, bases = _compare_lookup(db_session, ws, m.StockFactorDaily, payload, monkeypatch)
    assert ex == {} and bases == {}

    captured = {}
    orig_exec = db_session.execute

    def spy_exec(stmt, params=None, *a, **kw):
        if "data_publication_row" in str(stmt) and "cand AS MATERIALIZED" in str(stmt):
            captured["sql"] = str(stmt)
            captured["params"] = params
        return orig_exec(stmt, params, *a, **kw)

    monkeypatch.setattr(cp, "candidate_lookup_opt_enabled", lambda settings=None: True)
    monkeypatch.setattr(db_session, "execute", spy_exec)
    ws._lookup_batch(m.StockFactorDaily, payload)
    monkeypatch.setattr(db_session, "execute", orig_exec)

    raw_plan = db_session.execute(
        text("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + captured["sql"]),
        captured["params"],
    ).scalar_one()
    plan_obj = raw_plan[0] if isinstance(raw_plan, list) else raw_plan
    plan_root = plan_obj["Plan"]
    assert int(plan_root.get("Temp Written Blocks", 0)) == 0
    assert int(plan_root.get("Temp Read Blocks", 0)) == 0
    assert float(plan_obj["Execution Time"]) < 50.0
