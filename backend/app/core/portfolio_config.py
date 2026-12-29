from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

AllowedOpportunityStage = Literal[
    "LEFT_WATCH",
    "LEFT_REVERSAL",
    "RIGHT_SIDE_NEW",
    "RIGHT_SIDE",
    "TREND",
    "STRONG_TREND",
]


class StrictPortfolioConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CandidateConfig(StrictPortfolioConfig):
    source: Literal["STOCK_OPPORTUNITY_DAILY"]
    allowed_stages: list[AllowedOpportunityStage] = Field(min_length=1)
    ranking_field: Literal["opportunity_score", "trend_rank_score", "trend_score"]
    ranking_direction: Literal["DESC"]
    min_score: Decimal = Field(ge=0)
    top_n: int = Field(gt=0)
    # Optional long-term technical / liquidity / industry quality gates (off by default)
    min_rps120: Decimal | None = Field(default=None, ge=0, le=100)
    max_ma20_extension: Decimal | None = Field(default=None, gt=0)
    max_amount_ratio20: Decimal | None = Field(default=None, gt=0)
    max_turnover_rate_f: Decimal | None = Field(default=None, gt=0)
    excluded_industry_lifecycles: list[str] = Field(default_factory=list)
    require_positive_pe: bool = False
    max_pe_ttm: Decimal | None = Field(default=None, gt=0)
    # Optional strict PIT fundamental gates (ann_date <= trade_date; off by default)
    min_roe_dt: Decimal | None = None
    min_netprofit_yoy: Decimal | None = None
    min_or_yoy: Decimal | None = None
    max_debt_to_assets: Decimal | None = Field(default=None, gt=0, le=100)
    require_positive_ocfps: bool = False

    @field_validator("allowed_stages")
    @classmethod
    def validate_unique_stages(
        cls, value: list[AllowedOpportunityStage]
    ) -> list[AllowedOpportunityStage]:
        if len(value) != len(set(value)):
            raise ValueError("allowed_stages must not contain duplicates")
        return value


class PortfolioConstructionConfig(StrictPortfolioConfig):
    weighting: Literal["EQUAL"]
    max_positions: int = Field(gt=0)
    max_single_position_weight: Decimal = Field(gt=0, le=1)
    min_cash_ratio: Decimal = Field(ge=0, lt=1)
    max_new_positions_per_day: int = Field(gt=0)
    rebalance_frequency: Literal["DAILY"]
    sizing_basis: Literal["SIGNAL_CLOSE_TOTAL_ASSETS"]
    sizing_price: Literal["RAW_CLOSE"]
    quantity_rounding: Literal["FLOOR_TO_TRADABLE"]
    pending_order_policy: Literal["RECONCILE"]
    order_type: Literal["NEXT_OPEN"]
    small_delta_policy: Literal["SKIP"]


class PortfolioConfig(StrictPortfolioConfig):
    version: Literal["portfolio_v3"]
    account_mode: Literal["BACKTEST", "PAPER", "LIVE"]
    initial_cash_cny: Decimal = Field(gt=0)
    benchmark_code: str = Field(min_length=1)
    candidate: CandidateConfig
    construction: PortfolioConstructionConfig
