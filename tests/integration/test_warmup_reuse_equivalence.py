"""PG17 integration tests for WARMUP-REUSE-01 equivalence and fail-closed safety."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

from app.core.config import get_settings
from app.models import market_data as m
from app.models.data_publication import DataPublication, DataPublicationRow
from app.models.job import JobRun
from app.services.job_guard import create_queued_ingestion_job
from app.services.job_worker import claim_next_job, execute_claimed_job
from app.services.warmup_reuse import resolve_recalculation_warmup_start
from sqlalchemy import delete, func, select, update

from tests.integration.m16_6_support import isolated_contract_database
from tests.integration.test_business_recalc_performance import seed

EXCLUDED_COMPARE_COLS = frozenset(
    {"id", "calc_run_id", "calculated_at", "created_at", "updated_at"}
)


def _run_recalc_job(factory, start: date, end: date):
    with factory() as db:
        job = create_queued_ingestion_job(
            db,
            "recalculate",
            end,
            step="queued",
            metadata={
                "source": "manual",
                "mode": "manual",
                "start": start.isoformat(),
                "end": end.isoformat(),
                "evaluate_signals": False,
            },
        )
        job_id = job.id
        db.commit()
    with factory() as db:
        claimed = claim_next_job(db, worker_id="warmup-test-worker")
        assert claimed == job_id
        token = db.get(JobRun, job_id).execution_token
        execute_claimed_job(
            db,
            job_id,
            expected_worker="warmup-test-worker",
            expected_token=token,
        )
    with factory() as db:
        final = db.get(JobRun, job_id)
        pub = db.get(DataPublication, job_id)
        staged_total = int(
            db.scalar(
                select(func.count())
                .select_from(DataPublicationRow)
                .where(DataPublicationRow.publication_id == job_id)
            )
            or 0
        )
        staged_warmup = int(
            db.scalar(
                select(func.count())
                .select_from(DataPublicationRow)
                .where(
                    DataPublicationRow.publication_id == job_id,
                    DataPublicationRow.trade_date < start,
                )
            )
            or 0
        )
        return final, pub, staged_total, staged_warmup


def _snapshot_target_tables(factory, start: date, end: date) -> dict[str, list[dict]]:
    models = (
        m.StockTradeStatusDaily,
        m.StockFactorDaily,
        m.MarketDaily,
        m.SectorFactorDaily,
        m.StockStateDaily,
        m.StrategySignal,
        m.StockOpportunityDaily,
    )
    out: dict[str, list[dict]] = {}
    with factory() as db:
        for model in models:
            rows = db.scalars(
                select(model).where(model.trade_date >= start, model.trade_date <= end)
            ).all()
            items = []
            for row in rows:
                data = {
                    col.name: getattr(row, col.name)
                    for col in model.__table__.columns
                    if col.name not in EXCLUDED_COMPARE_COLS
                }
                items.append(data)
            items.sort(key=lambda d: tuple(str(d.get(k)) for k in sorted(d)))
            out[model.__tablename__] = items
    return out


def test_warmup_reuse_pg17_zero_diff_equivalence_and_fail_closed(monkeypatch):
    def run_arm(opt_enabled: bool):
        get_settings.cache_clear()
        monkeypatch.setenv(
            "RECALCULATION_LATENCY_OPTIMIZATION_ENABLED",
            "true" if opt_enabled else "false",
        )
        get_settings.cache_clear()
        with isolated_contract_database(monkeypatch) as (factory, _engine):
            days = seed(factory, include_closed=False, history_days=220)
            open_days = [d for d in days if d.weekday() < 5]
            with factory() as db:
                db.execute(
                    update(m.StockBasic).values(
                        list_date=date(2020, 1, 1),
                        delist_date=None,
                        list_status="L",
                    )
                )
                db.execute(
                    update(m.StockDaily).values(pre_close=20, pct_chg=0)
                )
                db.execute(
                    update(m.StockDailyBasic).values(total_mv=1000000, circ_mv=1000000)
                )
                db.execute(
                    update(m.SectorMember).values(is_latest=True, valid_from=date(2020, 1, 1))
                )
                db.add(
                    m.SectorMember(
                        sector_id=101,
                        ts_code="000002.SZ",
                        valid_from=date(2020, 1, 1),
                        is_latest=True,
                    )
                )
                db.commit()
            warmup_start, warmup_end = open_days[130], open_days[-6]
            target_start, target_end = open_days[-5], open_days[-1]
            monkeypatch.setattr(
                "app.services.recalculation._factor_warmup_start",
                lambda _db, _start, trading_days=250: warmup_start,
            )

            # 1) Seed published warmup window [warmup_start..warmup_end]
            seed_job, seed_pub, _, _ = _run_recalc_job(factory, warmup_start, warmup_end)
            assert seed_job.status == "SUCCESS"
            assert seed_pub.state == "PUBLISHED"

            # 2) Incremental recalculation for [days[-5]..days[-1]]
            inc_job, inc_pub, staged_total, staged_warmup = _run_recalc_job(
                factory, target_start, target_end
            )
            assert inc_job.status == "SUCCESS"
            assert inc_pub.state == "PUBLISHED"
            snap = _snapshot_target_tables(factory, target_start, target_end)

            # 3) On the ON arm, also verify real PG17 fail-closed triggers!
            fail_reasons = {}
            if opt_enabled:
                settings = get_settings()
                with factory() as db:
                    ok = resolve_recalculation_warmup_start(
                        db,
                        start=target_start,
                        end=target_end,
                        analysis_start=warmup_start,
                        mode="manual",
                        dirty_ranges=[],
                        strategy=settings.strategy,
                        algo_version=settings.algo_version,
                        enabled=True,
                    )
                    assert ok.reused is True and ok.effective_start == target_start

                    # Newer raw timestamp -> fail closed
                    db.execute(
                        update(m.StockDaily)
                        .where(m.StockDaily.trade_date == warmup_end)
                        .values(source_updated_at=datetime.now(UTC) + timedelta(minutes=5))
                    )
                    db.flush()
                    r_raw = resolve_recalculation_warmup_start(
                        db,
                        start=target_start,
                        end=target_end,
                        analysis_start=warmup_start,
                        mode="manual",
                        dirty_ranges=[],
                        strategy=settings.strategy,
                        algo_version=settings.algo_version,
                        enabled=True,
                    )
                    fail_reasons["raw_newer"] = (r_raw.reused, r_raw.reason)
                    db.rollback()

                    # Unresolved dirty range -> fail closed
                    db.add(
                        m.DataDirtyRange(
                            dataset="stock_daily",
                            dirty_start_date=warmup_end,
                            dirty_end_date=warmup_end,
                            status="OPEN",
                            reason="test",
                        )
                    )
                    db.flush()
                    r_dirty = resolve_recalculation_warmup_start(
                        db,
                        start=target_start,
                        end=target_end,
                        analysis_start=warmup_start,
                        mode="manual",
                        dirty_ranges=[],
                        strategy=settings.strategy,
                        algo_version=settings.algo_version,
                        enabled=True,
                    )
                    fail_reasons["dirty"] = (r_dirty.reused, r_dirty.reason)
                    db.rollback()

                    # Missing warmup day -> fail closed
                    db.execute(
                        delete(m.StockStateDaily).where(
                            m.StockStateDaily.trade_date == warmup_end
                        )
                    )
                    db.flush()
                    r_miss = resolve_recalculation_warmup_start(
                        db,
                        start=target_start,
                        end=target_end,
                        analysis_start=warmup_start,
                        mode="manual",
                        dirty_ranges=[],
                        strategy=settings.strategy,
                        algo_version=settings.algo_version,
                        enabled=True,
                    )
                    fail_reasons["missing"] = (r_miss.reused, r_miss.reason)
                    db.rollback()

            return (
                inc_job.job_metadata,
                staged_total,
                staged_warmup,
                snap,
                fail_reasons,
                target_start,
            )

    meta_off, total_off, warmup_off, snap_off, _, _ = run_arm(False)
    meta_on, total_on, warmup_on, snap_on, fail_reasons, target_start = run_arm(True)
    get_settings.cache_clear()

    # Warmup reuse activated on ON, disabled on OFF.
    assert meta_off["warmup_reused"] is False
    assert warmup_off > 0
    assert meta_on["warmup_reused"] is True
    assert meta_on["warmup_reuse_reason"] == "published_warmup_verified"
    assert meta_on["effective_stage_start"] == target_start.isoformat()
    assert warmup_on == 0
    assert total_on < total_off

    # 100% 0-diff financial equivalence across ALL 7 published tables!
    assert snap_on == snap_off
    assert len(snap_on["stock_factor_daily"]) > 0

    # All 3 PG17 fail-closed triggers refused warmup reuse!
    assert fail_reasons["raw_newer"] == (False, "raw_newer_than_derived_stock_daily")
    assert fail_reasons["dirty"] == (False, "unresolved_dirty_range")
    assert fail_reasons["missing"] == (False, "incomplete_stock_state_daily")
