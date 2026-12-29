from datetime import date, timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import and_, desc, func, select
from sqlalchemy.orm import Session

from app.api.v1.common import clamp_limit, clamp_offset, envelope, iso, latest_date, scalar_count
from app.core.clock import business_today
from app.core.config import get_settings
from app.core.published_db import get_published_db as get_db
from app.models.market_data import (
    Sector,
    StockBasic,
    StockDaily,
    StockDailyBasic,
    StockFactorDaily,
    StockOpportunityDaily,
    StockStateDaily,
    StrategySignal,
)
from app.providers.gateway import market_data_gateway
from app.services.analysis_filters import opportunity_identity_filters
from app.services.analysis_identity import (
    FACTOR_CALC_VERSION,
    SIGNAL_CALC_VERSION,
    TREND_CALC_VERSION,
    analysis_strategy_hash,
)
from app.services.fundamentals import load_pit_fundamentals
from app.services.realtime_kline import load_realtime_kline

router = APIRouter()


@router.get("/right-side")
def right_side(
    trade_date: date | None = None,
    new_only: bool = True,
    limit: int = 50,
    offset: int = 0,
    algo_version: str | None = None,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return _state_pool(
        db=db,
        trade_date=trade_date,
        states=["S3"],
        new_only=new_only,
        limit=limit,
        offset=offset,
        algo_version=algo_version,
    )


@router.get("/trends")
def trends(
    trade_date: date | None = None,
    states: str = "S4,S5",
    limit: int = 50,
    offset: int = 0,
    algo_version: str | None = None,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    parsed_states = [state.strip() for state in states.split(",") if state.strip()]
    return _state_pool(
        db=db,
        trade_date=trade_date,
        states=parsed_states or ["S4", "S5"],
        new_only=False,
        limit=limit,
        offset=offset,
        algo_version=algo_version,
    )


@router.get("/decay")
def decay(
    trade_date: date | None = None,
    limit: int = 50,
    offset: int = 0,
    algo_version: str | None = None,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    return _state_pool(
        db=db,
        trade_date=trade_date,
        states=["S6"],
        new_only=False,
        limit=limit,
        offset=offset,
        algo_version=algo_version,
    )


@router.get("/long-quality")
def long_quality(
    trade_date: date | None = None,
    limit: int = 80,
    offset: int = 0,
    max_pe_ttm: float | None = None,
    algo_version: str | None = None,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """V2-C high-quality long-term picks: tech structure + strict PIT fundamentals."""
    settings = get_settings()
    version = algo_version or settings.algo_version
    hash_value = analysis_strategy_hash(settings.strategy)
    target = trade_date or latest_date(
        db,
        StockStateDaily.trade_date,
        StockStateDaily.algo_version == version,
        StockStateDaily.calc_version == TREND_CALC_VERSION,
        StockStateDaily.config_hash == hash_value,
        StockStateDaily.state.in_(["S3", "S4", "S5"]),
    )
    if not target:
        return envelope([], {"trade_date": None, "limit": limit, "offset": offset, "total": 0})

    row_limit = clamp_limit(limit)
    row_offset = clamp_offset(offset)
    excluded_lifecycles = {"CLIMAX", "DIVERGENCE", "COLD"}

    stmt = (
        select(
            StockStateDaily.trade_date,
            StockStateDaily.ts_code,
            StockBasic.name,
            StockBasic.industry,
            StockStateDaily.state,
            StockStateDaily.previous_state,
            StockStateDaily.state_day_count,
            StockStateDaily.is_new_state,
            StockStateDaily.right_side_score,
            StockStateDaily.trend_score,
            StockStateDaily.opportunity_score,
            StockStateDaily.primary_sector_id,
            Sector.name.label("sector_name"),
            StockStateDaily.sector_heat,
            StockStateDaily.market_score,
            StockStateDaily.fast_transition,
            StockStateDaily.reason_codes,
            StockFactorDaily.adj_close,
            StockFactorDaily.ma20,
            StockFactorDaily.rps120,
            StockFactorDaily.amount_ratio20,
            StockDailyBasic.turnover_rate_f,
            StockDailyBasic.pe_ttm,
            StockDailyBasic.pb,
            StockDailyBasic.total_mv,
            StockOpportunityDaily.industry_lifecycle,
        )
        .select_from(StockStateDaily)
        .join(
            StockFactorDaily,
            (StockFactorDaily.trade_date == StockStateDaily.trade_date)
            & (StockFactorDaily.ts_code == StockStateDaily.ts_code)
            & (StockFactorDaily.calc_version == FACTOR_CALC_VERSION)
            & (StockFactorDaily.config_hash == hash_value),
        )
        .join(
            StockDailyBasic,
            (StockDailyBasic.trade_date == StockStateDaily.trade_date)
            & (StockDailyBasic.ts_code == StockStateDaily.ts_code),
        )
        .outerjoin(
            StockOpportunityDaily,
            and_(
                StockOpportunityDaily.trade_date == StockStateDaily.trade_date,
                StockOpportunityDaily.ts_code == StockStateDaily.ts_code,
                *opportunity_identity_filters(
                    settings, algo_version=version, strategy_hash=hash_value
                ),
            ),
        )
        .outerjoin(StockBasic, StockStateDaily.ts_code == StockBasic.ts_code)
        .outerjoin(Sector, StockStateDaily.primary_sector_id == Sector.sector_id)
        .where(
            StockStateDaily.trade_date == target,
            StockStateDaily.algo_version == version,
            StockStateDaily.calc_version == TREND_CALC_VERSION,
            StockStateDaily.config_hash == hash_value,
            StockStateDaily.state.in_(["S3", "S4", "S5"]),
            StockFactorDaily.rps120 >= 75,
            StockFactorDaily.ma20 > 0,
            StockFactorDaily.amount_ratio20 < 2.5,
            StockDailyBasic.turnover_rate_f < 10,
        )
    )
    raw_rows = db.execute(stmt).mappings().all()
    tech_passed: list[dict[str, Any]] = []
    for row in raw_rows:
        close = row["adj_close"]
        ma20 = row["ma20"]
        if close is None or ma20 is None or float(ma20) <= 0:
            continue
        ext = (float(close) - float(ma20)) / float(ma20)
        if ext >= 0.08:
            continue
        lifecycle = (row["industry_lifecycle"] or "").upper()
        if lifecycle in excluded_lifecycles:
            continue
        item = _mapping_payload(dict(row))
        item["ma20_extension_pct"] = round(ext * 100.0, 2)
        pe_val = row.get("pe_ttm")
        if max_pe_ttm is not None and (
            pe_val is None or float(pe_val) <= 0 or float(pe_val) > max_pe_ttm
        ):
            continue
        item["pe_ttm"] = round(float(pe_val), 2) if pe_val is not None else None
        pb_val = row.get("pb")
        item["pb"] = round(float(pb_val), 2) if pb_val is not None else None
        total_mv = row.get("total_mv")
        item["total_mv_yi"] = round(float(total_mv) / 10000.0, 1) if total_mv is not None else None
        tech_passed.append(item)

    fina_by_code = load_pit_fundamentals(db, target, [r["ts_code"] for r in tech_passed])
    quality_rows: list[dict[str, Any]] = []
    for item in tech_passed:
        fina = fina_by_code.get(item["ts_code"])
        if fina is None:
            continue
        if (
            fina.roe_dt is None or fina.roe_dt < 5
            or fina.netprofit_yoy is None or fina.netprofit_yoy < 10
            or fina.or_yoy is None or fina.or_yoy < 5
            or fina.ocfps is None or fina.ocfps <= 0
            or fina.debt_to_assets is None or fina.debt_to_assets > 65
        ):
            continue
        item["roe_dt"] = float(fina.roe_dt)
        item["netprofit_yoy"] = float(fina.netprofit_yoy)
        item["or_yoy"] = float(fina.or_yoy)
        item["debt_to_assets"] = float(fina.debt_to_assets)
        item["ocfps"] = float(fina.ocfps)
        item["fina_end_date"] = fina.end_date.isoformat()
        quality_rows.append(item)

    quality_rows.sort(
        key=lambda r: (float(r.get("rps120") or 0), float(r.get("roe_dt") or 0)),
        reverse=True,
    )
    total = len(quality_rows)
    sliced = quality_rows[row_offset : row_offset + row_limit]
    return envelope(
        sliced,
        {
            "trade_date": target.isoformat(),
            "preset": "V2_C_TECH_PIT_QUALITY",
            "algo_version": version,
            "limit": row_limit,
            "offset": row_offset,
            "total": total,
        },
    )


@router.get("/{ts_code}/realtime-kline")
def realtime_kline(
    ts_code: str,
    days: int = 180,
    end: date | None = None,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    stock = db.get(StockBasic, ts_code)
    target_end = end or business_today()
    natural_days = max(30, min(days, 730))
    start = target_end - timedelta(days=natural_days)

    try:
        result = load_realtime_kline(
            db,
            lambda: market_data_gateway(db),
            ts_code=ts_code,
            start=start,
            end=target_end,
            cache_seconds=get_settings().realtime_kline_cache_seconds,
            negative_cache_seconds=get_settings().realtime_kline_negative_cache_seconds,
        )
    except Exception as exc:
        detail = f"tushare realtime kline failed: {exc}"
        raise HTTPException(status_code=502, detail=detail) from exc

    rows = [{**row, "trade_date": row["trade_date"].isoformat()} for row in result.rows]

    return envelope(
        {
            "stock": _stock_payload(stock) if stock else {"ts_code": ts_code, "name": None},
            "source": result.source,
            "stored": False,
            "days": natural_days,
            "start": start.isoformat(),
            "end": target_end.isoformat(),
            "rows": rows,
        },
        {"source": result.source, "stored": False, "rows": len(rows)},
    )


@router.get("/{ts_code}/overview")
def overview(
    ts_code: str,
    trade_date: date | None = None,
    algo_version: str | None = None,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    settings = get_settings()
    version = algo_version or settings.algo_version
    hash_value = analysis_strategy_hash(settings.strategy)
    target = trade_date or latest_date(
        db,
        StockStateDaily.trade_date,
        StockStateDaily.algo_version == version,
        StockStateDaily.calc_version == TREND_CALC_VERSION,
        StockStateDaily.config_hash == hash_value,
    )
    stock = db.get(StockBasic, ts_code)
    if not stock:
        raise HTTPException(status_code=404, detail="stock not found")

    state = None
    factor = None
    daily = None
    signals: list[StrategySignal] = []
    if target:
        state = db.execute(
            select(StockStateDaily).where(
                StockStateDaily.trade_date == target,
                StockStateDaily.ts_code == ts_code,
                StockStateDaily.algo_version == version,
                StockStateDaily.calc_version == TREND_CALC_VERSION,
                StockStateDaily.config_hash == hash_value,
            )
        ).scalar_one_or_none()
        factor = db.execute(
            select(StockFactorDaily).where(
                StockFactorDaily.trade_date == target,
                StockFactorDaily.ts_code == ts_code,
                StockFactorDaily.calc_version == FACTOR_CALC_VERSION,
                StockFactorDaily.config_hash == hash_value,
            )
        ).scalar_one_or_none()
        daily = db.get(StockDaily, {"trade_date": target, "ts_code": ts_code})
        signals = (
            db.execute(
                select(StrategySignal)
                .where(
                    StrategySignal.trade_date == target,
                    StrategySignal.ts_code == ts_code,
                    StrategySignal.algo_version == version,
                    StrategySignal.calc_version == SIGNAL_CALC_VERSION,
                    StrategySignal.config_hash == hash_value,
                )
                .order_by(StrategySignal.signal_type)
            )
            .scalars()
            .all()
        )

    sector = db.get(Sector, state.primary_sector_id) if state and state.primary_sector_id else None
    return envelope(
        {
            "stock": _stock_payload(stock),
            "trade_date": target.isoformat() if target else None,
            "daily": _model_payload(daily) if daily else None,
            "factor": _model_payload(factor) if factor else None,
            "state": _model_payload(state) if state else None,
            "sector": _sector_payload(sector) if sector else None,
            "signals": [_model_payload(signal) for signal in signals],
        }
    )


@router.get("/{ts_code}/history")
def history(
    ts_code: str,
    start: date | None = None,
    end: date | None = None,
    algo_version: str | None = None,
    limit: int = 240,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    settings = get_settings()
    version = algo_version or settings.algo_version
    hash_value = analysis_strategy_hash(settings.strategy)
    if not db.get(StockBasic, ts_code):
        raise HTTPException(status_code=404, detail="stock not found")

    row_limit = clamp_limit(limit, default=240, maximum=1000)
    stmt = (
        select(StockStateDaily)
        .where(
            StockStateDaily.ts_code == ts_code,
            StockStateDaily.algo_version == version,
            StockStateDaily.calc_version == TREND_CALC_VERSION,
            StockStateDaily.config_hash == hash_value,
        )
        .order_by(desc(StockStateDaily.trade_date))
        .limit(row_limit)
    )
    if start:
        stmt = stmt.where(StockStateDaily.trade_date >= start)
    if end:
        stmt = stmt.where(StockStateDaily.trade_date <= end)
    rows = db.execute(stmt).scalars().all()
    rows = sorted(rows, key=lambda row: row.trade_date)
    return envelope([_model_payload(row) for row in rows], {"limit": row_limit})


@router.get("/{ts_code}/factors")
def factors(
    ts_code: str,
    start: date | None = None,
    end: date | None = None,
    limit: int = 240,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    if not db.get(StockBasic, ts_code):
        raise HTTPException(status_code=404, detail="stock not found")

    hash_value = analysis_strategy_hash(get_settings().strategy)
    row_limit = clamp_limit(limit, default=240, maximum=1000)
    stmt = (
        select(StockFactorDaily)
        .where(
            StockFactorDaily.ts_code == ts_code,
            StockFactorDaily.calc_version == FACTOR_CALC_VERSION,
            StockFactorDaily.config_hash == hash_value,
        )
        .order_by(desc(StockFactorDaily.trade_date))
        .limit(row_limit)
    )
    if start:
        stmt = stmt.where(StockFactorDaily.trade_date >= start)
    if end:
        stmt = stmt.where(StockFactorDaily.trade_date <= end)
    rows = db.execute(stmt).scalars().all()
    rows = sorted(rows, key=lambda row: row.trade_date)
    return envelope([_model_payload(row) for row in rows], {"limit": row_limit})


def _state_pool(
    db: Session,
    trade_date: date | None,
    states: list[str],
    new_only: bool,
    limit: int,
    offset: int,
    algo_version: str | None,
) -> dict[str, Any]:
    settings = get_settings()
    version = algo_version or settings.algo_version
    hash_value = analysis_strategy_hash(settings.strategy)
    target = trade_date or latest_date(
        db,
        StockStateDaily.trade_date,
        StockStateDaily.algo_version == version,
        StockStateDaily.calc_version == TREND_CALC_VERSION,
        StockStateDaily.config_hash == hash_value,
    )
    if not target:
        return envelope([], {"trade_date": None, "limit": limit, "offset": offset, "total": 0})

    row_limit = clamp_limit(limit)
    row_offset = clamp_offset(offset)
    filters = [
        StockStateDaily.trade_date == target,
        StockStateDaily.algo_version == version,
        StockStateDaily.calc_version == TREND_CALC_VERSION,
        StockStateDaily.config_hash == hash_value,
        StockStateDaily.state.in_(states),
    ]
    if new_only:
        filters.append(StockStateDaily.is_new_state.is_(True))

    stmt = (
        select(
            StockStateDaily.trade_date,
            StockStateDaily.ts_code,
            StockBasic.name,
            StockBasic.industry,
            StockStateDaily.state,
            StockStateDaily.previous_state,
            StockStateDaily.state_day_count,
            StockStateDaily.is_new_state,
            StockStateDaily.right_side_score,
            StockStateDaily.trend_score,
            StockStateDaily.opportunity_score,
            StockStateDaily.primary_sector_id,
            Sector.name.label("sector_name"),
            StockStateDaily.sector_heat,
            StockStateDaily.market_score,
            StockStateDaily.fast_transition,
            StockStateDaily.reason_codes,
        )
        .select_from(StockStateDaily)
        .outerjoin(StockBasic, StockStateDaily.ts_code == StockBasic.ts_code)
        .outerjoin(Sector, StockStateDaily.primary_sector_id == Sector.sector_id)
        .where(*filters)
        .order_by(desc(StockStateDaily.opportunity_score), desc(StockStateDaily.trend_score))
        .limit(row_limit)
        .offset(row_offset)
    )
    total_stmt = select(func.count()).select_from(StockStateDaily).where(*filters)
    return envelope(
        [_mapping_payload(row) for row in db.execute(stmt).mappings().all()],
        {
            "trade_date": target.isoformat(),
            "states": states,
            "new_only": new_only,
            "algo_version": version,
            "limit": row_limit,
            "offset": row_offset,
            "total": scalar_count(db, total_stmt),
        },
    )


def _mapping_payload(row: dict[str, Any]) -> dict[str, Any]:
    return {key: iso(value) for key, value in dict(row).items()}


def _model_payload(row: Any) -> dict[str, Any]:
    return {column.name: iso(getattr(row, column.name)) for column in row.__table__.columns}


def _stock_payload(row: StockBasic) -> dict[str, Any]:
    return _model_payload(row)


def _sector_payload(row: Sector) -> dict[str, Any]:
    return _model_payload(row)
