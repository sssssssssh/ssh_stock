import uuid
from datetime import date, timedelta
from typing import Any

import pandas as pd
from loguru import logger
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.market_data import (
    MarketDaily,
    SectorFactorDaily,
    SectorMember,
    StockFactorDaily,
    StockOpportunityDaily,
    StockStateDaily,
    Theme,
    ThemeFactorDaily,
    TradeCalendar,
)
from app.repositories.calculation_frame import read_calculation_frame
from app.repositories.replace_slice import replace_slice_rows
from app.services.analysis_identity import (
    FACTOR_CALC_VERSION,
    MARKET_CALC_VERSION,
    OPPORTUNITY_CALC_VERSION,
    SECTOR_CALC_VERSION,
    THEME_CALC_VERSION,
    TREND_CALC_VERSION,
    analysis_strategy_hash,
)
from app.services.calc_metadata import calculation_metadata, config_hash
from app.services.calculation_progress import run_calculation
from app.services.opportunity.engine import OpportunityConfig, calculate_opportunities
from app.services.theme.membership import resolve_theme_memberships


class OpportunityService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()

    def recalc(
        self,
        start: date,
        end: date,
        algo_version: str | None = None,
        calc_run_id: uuid.UUID | None = None,
    ) -> int:
        from app.services.calculation_policy import recalc_latency_opt_enabled

        optimize_latency = recalc_latency_opt_enabled(self.settings)
        version = algo_version or self.settings.algo_version
        lookback_start = start - timedelta(days=190)
        strategy_hash = analysis_strategy_hash(self.settings.strategy)
        opportunity_hash = config_hash(self.settings.opportunity_config)
        market_trade_dates = list(
            self.db.execute(
                select(TradeCalendar.cal_date)
                .where(
                    TradeCalendar.cal_date >= lookback_start,
                    TradeCalendar.cal_date <= end,
                    TradeCalendar.is_open.is_(True),
                )
                .order_by(TradeCalendar.cal_date)
            )
            .scalars()
            .all()
        )
        theme_members = resolve_theme_memberships(self.db, market_trade_dates).members
        frame = run_calculation("opportunity.compute", calculate_opportunities,
            factors=self._versioned_frame(
                StockFactorDaily, lookback_start, end, FACTOR_CALC_VERSION, strategy_hash
            ),
            states=self._states(lookback_start, end, version, strategy_hash),
            market=self._versioned_frame(
                MarketDaily, lookback_start, end, MARKET_CALC_VERSION, strategy_hash
            ),
            sector_members=self._all_frame(SectorMember),
            sector_factors=self._versioned_frame(
                SectorFactorDaily, lookback_start, end, SECTOR_CALC_VERSION, strategy_hash
            ),
            themes=self._all_frame(Theme),
            theme_members=theme_members,
            theme_factors=self._versioned_frame(
                ThemeFactorDaily,
                lookback_start,
                end,
                THEME_CALC_VERSION,
                opportunity_hash,
            ),
            start=start,
            end=end,
            algo_version=version,
            config=OpportunityConfig.from_dict(self.settings.opportunity_config),
            market_trade_dates=market_trade_dates,
            optimize_latency=optimize_latency,
        )
        metadata = calculation_metadata(
            config=self.settings.opportunity_config,
            calc_version=OPPORTUNITY_CALC_VERSION,
            calc_run_id=calc_run_id,
        )
        rows = [
            {**_clean(row), **metadata, "source_strategy_config_hash": strategy_hash}
            for row in frame.to_dict("records")
        ]
        count = replace_slice_rows(
            self.db,
            StockOpportunityDaily,
            rows,
            scope_filters=[
                StockOpportunityDaily.trade_date >= start,
                StockOpportunityDaily.trade_date <= end,
                StockOpportunityDaily.algo_version == version,
            ],
            key_columns=["trade_date", "ts_code", "algo_version"],
        )
        self.db.commit()
        logger.info("recalculated opportunities start={} end={} rows={}", start, end, count)
        return count

    def _versioned_frame(
        self,
        model: type,
        start: date,
        end: date,
        calc_version: str,
        hash_value: str,
    ) -> pd.DataFrame:
        filters = [
            model.trade_date >= start,
            model.trade_date <= end,
            model.calc_version == calc_version,
            model.config_hash == hash_value,
        ]
        if model is ThemeFactorDaily:
            filters.append(
                ThemeFactorDaily.source_strategy_config_hash
                == analysis_strategy_hash(self.settings.strategy)
            )
        return read_calculation_frame(
            self.db, select(*model.__table__.columns).where(*filters),
            name=f"opportunity.{model.__tablename__}",
        )

    def _states(self, start: date, end: date, algo_version: str, hash_value: str) -> pd.DataFrame:
        frame = read_calculation_frame(
            self.db,
            select(*StockStateDaily.__table__.columns).where(
                StockStateDaily.trade_date >= start,
                StockStateDaily.trade_date <= end,
                StockStateDaily.algo_version == algo_version,
                StockStateDaily.calc_version == TREND_CALC_VERSION,
                StockStateDaily.config_hash == hash_value,
            ),
            name="opportunity.states",
        )
        # State carries its historical market_score too. MarketDaily is the
        # explicitly version-filtered source supplied to the engine; retaining
        # both would create market_score_x/y and remove the required input.
        return frame.drop(columns=["market_score"], errors="ignore")

    def _all_frame(self, model: type) -> pd.DataFrame:
        return read_calculation_frame(
            self.db, select(*model.__table__.columns),
            name=f"opportunity.{model.__tablename__}",
        )


def _clean(row: dict[str, Any]) -> dict[str, Any]:
    cleaned: dict[str, Any] = {}
    for key, value in row.items():
        if isinstance(value, (dict, list)):
            cleaned[key] = value
        elif pd.isna(value):
            cleaned[key] = None
        elif hasattr(value, "item"):
            cleaned[key] = value.item()
        else:
            cleaned[key] = value
    return cleaned
