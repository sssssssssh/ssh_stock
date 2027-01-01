"""Fail-closed warmup reuse verifier for incremental recalculation.

When a recalculation targets [start, end] with a 250-trading-day warmup window
[analysis_start, start - 1], recomputing and staging all 250 warmup days into
data_publication_row creates ~10x write amplification even though finish_publication()
never publishes dates before `start`.

This module verifies whether the published public.* tables already contain
complete, identity-matched, fresh warmup rows for every open trading day in
[analysis_start, start - 1]. If ANY check fails, it fails closed and falls back
to full `analysis_start` recomputation.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.market_data import (
    DataDirtyRange,
    MarketDaily,
    SectorFactorDaily,
    StockDaily,
    StockFactorDaily,
    StockLimitDaily,
    StockStateDaily,
    StockStDaily,
    StockSuspendDaily,
    StockTradeStatusDaily,
    TradeCalendar,
)
from app.services.analysis_identity import (
    FACTOR_CALC_VERSION,
    MARKET_CALC_VERSION,
    SECTOR_CALC_VERSION,
    TRADE_STATUS_CALC_VERSION,
    TREND_CALC_VERSION,
    analysis_strategy_hash,
)
from app.services.data_publication import published_table


@dataclass(frozen=True)
class WarmupReuseDecision:
    effective_start: date
    reused: bool
    reason: str
    warmup_days: int


def resolve_recalculation_warmup_start(
    db: Session,
    *,
    start: date,
    end: date,
    analysis_start: date,
    mode: str,
    dirty_ranges: list[DataDirtyRange],
    strategy: dict[str, Any],
    algo_version: str,
    enabled: bool,
) -> WarmupReuseDecision:
    """Return `start` if published warmup is provably reusable, else `analysis_start`."""
    if not enabled:
        return WarmupReuseDecision(analysis_start, False, "optimization_disabled", 0)
    if mode == "dirty_repair" or dirty_ranges:
        return WarmupReuseDecision(analysis_start, False, "dirty_repair_mode", 0)
    if start <= analysis_start:
        return WarmupReuseDecision(analysis_start, False, "no_warmup_window", 0)

    has_unresolved_dirty = db.scalar(
        select(DataDirtyRange.id)
        .where(
            DataDirtyRange.status.in_(("OPEN", "PROCESSING", "FAILED")),
            DataDirtyRange.dirty_start_date < start,
            DataDirtyRange.dirty_end_date >= analysis_start,
        )
        .limit(1)
    )
    if has_unresolved_dirty is not None:
        return WarmupReuseDecision(analysis_start, False, "unresolved_dirty_range", 0)

    warmup_dates = list(
        db.scalars(
            select(TradeCalendar.cal_date)
            .where(
                TradeCalendar.is_open.is_(True),
                TradeCalendar.cal_date >= analysis_start,
                TradeCalendar.cal_date < start,
            )
            .order_by(TradeCalendar.cal_date)
        )
    )
    if not warmup_dates:
        return WarmupReuseDecision(analysis_start, False, "no_warmup_trading_days", 0)

    expected_days = len(warmup_dates)
    warmup_end = warmup_dates[-1]
    strategy_hash = analysis_strategy_hash(strategy)

    derived_checks = (
        (StockTradeStatusDaily, TRADE_STATUS_CALC_VERSION, None),
        (StockFactorDaily, FACTOR_CALC_VERSION, None),
        (MarketDaily, MARKET_CALC_VERSION, None),
        (SectorFactorDaily, SECTOR_CALC_VERSION, None),
        (StockStateDaily, TREND_CALC_VERSION, algo_version),
    )

    per_day_oldest_derived: dict[date, datetime] = {}
    for model, expected_version, expected_algo in derived_checks:
        tbl = published_table(model)
        filters = [
            tbl.c.trade_date >= analysis_start,
            tbl.c.trade_date <= warmup_end,
            tbl.c.calc_version == expected_version,
            tbl.c.config_hash == strategy_hash,
        ]
        if expected_algo is not None:
            filters.append(tbl.c.algo_version == expected_algo)
        per_day_rows = db.execute(
            select(tbl.c.trade_date, func.min(tbl.c.calculated_at))
            .where(*filters)
            .group_by(tbl.c.trade_date)
        ).all()
        if len(per_day_rows) != expected_days or any(ts is None for _, ts in per_day_rows):
            return WarmupReuseDecision(
                analysis_start,
                False,
                f"incomplete_{model.__tablename__}",
                expected_days,
            )
        for day, min_calc_at in per_day_rows:
            prev = per_day_oldest_derived.get(day)
            if prev is None or min_calc_at < prev:
                per_day_oldest_derived[day] = min_calc_at

    # Boundary parity check on the last warmup day right before `start`.
    factor_tbl = published_table(StockFactorDaily)
    state_tbl = published_table(StockStateDaily)
    factor_boundary_cnt = int(
        db.scalar(
            select(func.count())
            .select_from(factor_tbl)
            .where(
                factor_tbl.c.trade_date == warmup_end,
                factor_tbl.c.calc_version == FACTOR_CALC_VERSION,
                factor_tbl.c.config_hash == strategy_hash,
            )
        )
        or 0
    )
    state_boundary_cnt = int(
        db.scalar(
            select(func.count())
            .select_from(state_tbl)
            .where(
                state_tbl.c.trade_date == warmup_end,
                state_tbl.c.calc_version == TREND_CALC_VERSION,
                state_tbl.c.config_hash == strategy_hash,
                state_tbl.c.algo_version == algo_version,
            )
        )
        or 0
    )
    if factor_boundary_cnt == 0 or factor_boundary_cnt != state_boundary_cnt:
        return WarmupReuseDecision(
            analysis_start,
            False,
            "boundary_row_count_mismatch",
            expected_days,
        )

    # Per-day raw freshness check: fail closed if any warmup date's raw row was
    # updated after THAT SAME date's derived rows were computed.
    raw_checks = (
        (StockDaily, "source_updated_at"),
        (StockStDaily, "updated_at"),
        (StockSuspendDaily, "updated_at"),
        (StockLimitDaily, "updated_at"),
    )
    for raw_model, ts_col in raw_checks:
        raw_day_rows = db.execute(
            select(raw_model.trade_date, func.max(getattr(raw_model, ts_col)))
            .where(
                raw_model.trade_date >= analysis_start,
                raw_model.trade_date <= warmup_end,
            )
            .group_by(raw_model.trade_date)
        ).all()
        for day, max_raw_ts in raw_day_rows:
            derived_at = per_day_oldest_derived.get(day)
            if max_raw_ts is not None and derived_at is not None and max_raw_ts > derived_at:
                return WarmupReuseDecision(
                    analysis_start,
                    False,
                    f"raw_newer_than_derived_{raw_model.__tablename__}",
                    expected_days,
                )

    return WarmupReuseDecision(
        effective_start=start,
        reused=True,
        reason="published_warmup_verified",
        warmup_days=expected_days,
    )
