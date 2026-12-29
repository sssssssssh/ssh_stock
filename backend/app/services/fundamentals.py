"""Point-in-time (PIT) quarterly financial indicator ingestion and query service."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any

import pandas as pd
from loguru import logger
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models.fundamentals import StockFinaIndicator
from app.repositories.upsert import upsert_rows

QUARTER_END_SUFFIXES: tuple[str, ...] = ("0331", "0630", "0930", "1231")

_NUMERIC_FIELDS: tuple[str, ...] = (
    "roe",
    "roe_dt",
    "netprofit_yoy",
    "or_yoy",
    "debt_to_assets",
    "ocfps",
    "grossprofit_margin",
    "profit_dedt",
)


def quarterly_periods(start_year: int, end_year: int) -> list[str]:
    if start_year > end_year:
        raise ValueError("start_year must be <= end_year")
    return [
        f"{year}{suffix}"
        for year in range(start_year, end_year + 1)
        for suffix in QUARTER_END_SUFFIXES
    ]


def _parse_yyyymmdd(value: Any) -> date | None:
    if value is None or pd.isna(value):
        return None
    raw = str(value).strip()
    if len(raw) == 8 and raw.isdigit():
        return date(int(raw[:4]), int(raw[4:6]), int(raw[6:8]))
    try:
        return date.fromisoformat(raw[:10])
    except ValueError:
        return None


def _to_decimal(value: Any) -> Decimal | None:
    if value is None or pd.isna(value):
        return None
    try:
        dec = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        return None
    if dec.is_nan() or dec.is_infinite():
        return None
    return dec


def normalize_fina_indicator_frame(
    frame: pd.DataFrame,
    *,
    now: datetime | None = None,
) -> list[dict[str, Any]]:
    if frame is None or frame.empty:
        return []
    timestamp = now or datetime.now(UTC)
    deduped: dict[tuple[str, date, date], dict[str, Any]] = {}
    for record in frame.to_dict("records"):
        ts_code = str(record.get("ts_code") or "").strip()
        end_date = _parse_yyyymmdd(record.get("end_date"))
        ann_date = _parse_yyyymmdd(record.get("ann_date"))
        if not ts_code or end_date is None or ann_date is None:
            continue
        row: dict[str, Any] = {
            "ts_code": ts_code,
            "end_date": end_date,
            "ann_date": ann_date,
            "source_updated_at": timestamp,
        }
        for field in _NUMERIC_FIELDS:
            row[field] = _to_decimal(record.get(field))
        deduped[(ts_code, end_date, ann_date)] = row
    return list(deduped.values())


def recent_quarterly_periods(as_of: date, count: int = 2) -> list[str]:
    """Return the most recent `count` ended quarterly reporting periods <= as_of."""
    if count <= 0:
        return []
    candidates: list[tuple[date, str]] = []
    for year in range(as_of.year - 2, as_of.year + 1):
        for suffix in QUARTER_END_SUFFIXES:
            end_dt = date(year, int(suffix[:2]), int(suffix[2:]))
            if end_dt <= as_of:
                candidates.append((end_dt, f"{year}{suffix}"))
    candidates.sort(key=lambda item: item[0])
    return [period for _, period in candidates[-count:]]


def sync_fina_periods(
    db: Session,
    provider: Any,
    periods: Sequence[str],
) -> dict[str, Any]:
    """Ingest specific quarterly PIT financial indicator periods."""
    total_rows = 0
    synced_periods: list[dict[str, Any]] = []
    for period in periods:
        frame = provider.get_fina_indicator(period)
        rows = normalize_fina_indicator_frame(frame)
        count = 0
        if rows:
            count = upsert_rows(
                db,
                StockFinaIndicator,
                rows,
                conflict_columns=["ts_code", "end_date", "ann_date"],
            )
            db.commit()
        total_rows += count
        synced_periods.append({"period": period, "rows": count})
        logger.info("synced stock_fina_indicator period={} rows={}", period, count)
    return {
        "periods": len(periods),
        "total_rows": total_rows,
        "details": synced_periods,
    }


def sync_recent_fina_indicators(
    db: Session,
    provider: Any,
    *,
    as_of: date,
    count: int = 2,
) -> dict[str, Any]:
    """Ingest the most recent `count` ended quarterly reporting periods <= as_of."""
    periods = recent_quarterly_periods(as_of, count=count)
    return sync_fina_periods(db, provider, periods)


def sync_fina_indicators(
    db: Session,
    provider: Any,
    *,
    start_year: int,
    end_year: int,
) -> dict[str, Any]:
    """Ingest quarterly PIT financial indicators via provider.get_fina_indicator(period)."""
    periods = quarterly_periods(start_year, end_year)
    result = sync_fina_periods(db, provider, periods)
    return {
        "start_year": start_year,
        "end_year": end_year,
        **result,
    }


def load_pit_fundamentals(
    db: Session,
    trade_date: date,
    ts_codes: Sequence[str],
) -> dict[str, StockFinaIndicator]:
    """Return latest PIT financial indicator per ts_code strictly with ann_date <= trade_date."""
    codes = sorted({code for code in ts_codes if code})
    if not codes:
        return {}
    stmt = (
        select(StockFinaIndicator)
        .where(
            StockFinaIndicator.ts_code.in_(codes),
            StockFinaIndicator.ann_date <= trade_date,
        )
        .distinct(StockFinaIndicator.ts_code)
        .order_by(
            StockFinaIndicator.ts_code.asc(),
            desc(StockFinaIndicator.ann_date),
            desc(StockFinaIndicator.end_date),
        )
    )
    rows = db.scalars(stmt).all()
    return {row.ts_code: row for row in rows}
