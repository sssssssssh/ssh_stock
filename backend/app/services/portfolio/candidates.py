from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.portfolio_config import CandidateConfig, PortfolioConfig
from app.core.published_db import published_snapshot
from app.domain.portfolio import CandidateSourceIdentity, SignalCandidate
from app.models.market_data import (
    StockDailyBasic,
    StockFactorDaily,
    StockOpportunityDaily,
)
from app.services.analysis_filters import opportunity_identity_filters
from app.services.analysis_identity import FACTOR_CALC_VERSION, analysis_strategy_hash
from app.services.fundamentals import load_pit_fundamentals
from app.services.portfolio.contracts import CandidateBatch
from app.services.portfolio.source_integrity import check_portfolio_source_integrity


class OpportunityCandidateProvider:
    """Read-only adapter over the current StockOpportunityDaily identity."""

    _RANKING_FIELDS = {
        "opportunity_score": StockOpportunityDaily.opportunity_score,
        "trend_rank_score": StockOpportunityDaily.trend_rank_score,
        "trend_score": StockOpportunityDaily.trend_score,
    }

    def __init__(self, db: Session, settings: Settings | None = None) -> None:
        self.db = db
        self.settings = settings or get_settings()

    def list_candidates(self, trade_date: date, config: PortfolioConfig) -> CandidateBatch:
        with published_snapshot(self.db) as source:
            return self._list_candidates(source, trade_date, config)

    def _list_candidates(self, db, trade_date: date, config: PortfolioConfig) -> CandidateBatch:
        ranking_column = self._RANKING_FIELDS.get(config.candidate.ranking_field)
        if ranking_column is None:
            raise ValueError("unsupported portfolio candidate ranking field")
        identity = opportunity_identity_filters(self.settings)
        integrity = check_portfolio_source_integrity(
            db,
            trade_date,
            settings=self.settings,
        )
        rows = (
            db.execute(
                select(StockOpportunityDaily)
                .where(
                    StockOpportunityDaily.trade_date == trade_date,
                    *identity,
                    StockOpportunityDaily.opportunity_stage.in_(
                        config.candidate.allowed_stages
                    ),
                    ranking_column >= config.candidate.min_score,
                )
                .order_by(ranking_column.desc(), StockOpportunityDaily.ts_code.asc())
            )
            .scalars()
            .all()
        )
        rows = self._apply_quality_and_pit_filters(db, trade_date, rows, config.candidate)
        candidates = tuple(
            SignalCandidate(
                trade_date=row.trade_date,
                ts_code=row.ts_code,
                stage=row.opportunity_stage,
                state=row.state,
                score=Decimal(str(getattr(row, config.candidate.ranking_field))),
                rank_score=Decimal(
                    str(row.trend_rank_score)
                    if row.trend_rank_score is not None
                    else str(getattr(row, config.candidate.ranking_field))
                ),
                extension_risk=row.extension_risk,
                industry_sector_id=row.industry_sector_id,
                primary_theme_code=row.primary_theme_code,
                source_identity=CandidateSourceIdentity(
                    algo_version=row.algo_version,
                    opportunity_calc_version=row.calc_version,
                    opportunity_config_hash=row.config_hash,
                    source_strategy_config_hash=row.source_strategy_config_hash,
                ),
                reason_codes=_reason_codes(row.reason_codes),
            )
            for row in rows
        )
        return CandidateBatch(
            trade_date=trade_date,
            candidates=candidates,
            source_status=integrity.status,
            source_reason=integrity.reason,
            expected_count=integrity.expected_count,
            stock_daily_count=integrity.stock_daily_count,
            factor_count=integrity.factor_count,
            state_count=integrity.state_count,
            opportunity_count=integrity.opportunity_count,
            mismatch_layers=integrity.mismatch_layers,
            missing_code_samples=integrity.missing_code_samples,
            extra_code_samples=integrity.extra_code_samples,
        )

    def _apply_quality_and_pit_filters(
        self,
        db,
        trade_date: date,
        rows: list[StockOpportunityDaily],
        cfg: CandidateConfig,
    ) -> list[StockOpportunityDaily]:
        if not rows:
            return rows
        excluded_lifecycles = {str(v).upper() for v in cfg.excluded_industry_lifecycles if v}
        if excluded_lifecycles:
            rows = [
                row
                for row in rows
                if (row.industry_lifecycle or "").upper() not in excluded_lifecycles
            ]
        if not rows:
            return rows

        needs_factor = any(
            v is not None
            for v in (cfg.min_rps120, cfg.max_ma20_extension, cfg.max_amount_ratio20)
        )
        needs_basic = (
            cfg.max_turnover_rate_f is not None
            or cfg.require_positive_pe
            or cfg.max_pe_ttm is not None
        )
        needs_fina = (
            cfg.min_roe_dt is not None
            or cfg.min_netprofit_yoy is not None
            or cfg.min_or_yoy is not None
            or cfg.max_debt_to_assets is not None
            or cfg.require_positive_ocfps
        )
        if not (needs_factor or needs_basic or needs_fina):
            return rows

        codes = [row.ts_code for row in rows]
        factors_by_code: dict[str, StockFactorDaily] = {}
        if needs_factor:
            strategy_hash = analysis_strategy_hash(self.settings.strategy)
            factor_rows = db.scalars(
                select(StockFactorDaily).where(
                    StockFactorDaily.trade_date == trade_date,
                    StockFactorDaily.ts_code.in_(codes),
                    StockFactorDaily.calc_version == FACTOR_CALC_VERSION,
                    StockFactorDaily.config_hash == strategy_hash,
                )
            ).all()
            factors_by_code = {f.ts_code: f for f in factor_rows}

        basics_by_code: dict[str, StockDailyBasic] = {}
        if needs_basic:
            basic_rows = db.scalars(
                select(StockDailyBasic).where(
                    StockDailyBasic.trade_date == trade_date,
                    StockDailyBasic.ts_code.in_(codes),
                )
            ).all()
            basics_by_code = {b.ts_code: b for b in basic_rows}

        fina_by_code = load_pit_fundamentals(db, trade_date, codes) if needs_fina else {}

        filtered: list[StockOpportunityDaily] = []
        for row in rows:
            if needs_factor and not _passes_factor_filters(factors_by_code.get(row.ts_code), cfg):
                continue
            if needs_basic and not _passes_basic_filters(basics_by_code.get(row.ts_code), cfg):
                continue
            if needs_fina and not _passes_fina_filters(fina_by_code.get(row.ts_code), cfg):
                continue
            filtered.append(row)
        return filtered


def _to_dec(value: object) -> Decimal | None:
    if value is None:
        return None
    return Decimal(str(value))


def _passes_factor_filters(factor: StockFactorDaily | None, cfg: CandidateConfig) -> bool:
    if factor is None:
        return False
    if cfg.min_rps120 is not None:
        rps120 = _to_dec(factor.rps120)
        if rps120 is None or rps120 < cfg.min_rps120:
            return False
    if cfg.max_ma20_extension is not None:
        close = _to_dec(factor.adj_close)
        ma20 = _to_dec(factor.ma20)
        if close is None or ma20 is None or ma20 <= 0:
            return False
        if (close - ma20) / ma20 >= cfg.max_ma20_extension:
            return False
    if cfg.max_amount_ratio20 is not None:
        amt = _to_dec(factor.amount_ratio20)
        if amt is None or amt >= cfg.max_amount_ratio20:
            return False
    return True


def _passes_basic_filters(basic: StockDailyBasic | None, cfg: CandidateConfig) -> bool:
    if basic is None:
        return False
    if cfg.max_turnover_rate_f is not None:
        tr = _to_dec(basic.turnover_rate_f)
        if tr is None or tr >= cfg.max_turnover_rate_f:
            return False
    if cfg.require_positive_pe or cfg.max_pe_ttm is not None:
        pe = _to_dec(basic.pe_ttm)
        if pe is None or pe <= 0:
            return False
        if cfg.max_pe_ttm is not None and pe > cfg.max_pe_ttm:
            return False
    return True


def _passes_fina_filters(fina: object | None, cfg: CandidateConfig) -> bool:
    if fina is None:
        return False
    if cfg.min_roe_dt is not None:
        roe_dt = _to_dec(getattr(fina, "roe_dt", None))
        if roe_dt is None or roe_dt < cfg.min_roe_dt:
            return False
    if cfg.min_netprofit_yoy is not None:
        np_yoy = _to_dec(getattr(fina, "netprofit_yoy", None))
        if np_yoy is None or np_yoy < cfg.min_netprofit_yoy:
            return False
    if cfg.min_or_yoy is not None:
        or_yoy = _to_dec(getattr(fina, "or_yoy", None))
        if or_yoy is None or or_yoy < cfg.min_or_yoy:
            return False
    if cfg.max_debt_to_assets is not None:
        debt = _to_dec(getattr(fina, "debt_to_assets", None))
        if debt is None or debt > cfg.max_debt_to_assets:
            return False
    if cfg.require_positive_ocfps:
        ocfps = _to_dec(getattr(fina, "ocfps", None))
        if ocfps is None or ocfps <= 0:
            return False
    return True


def _reason_codes(value: object) -> tuple[str, ...]:
    if isinstance(value, list):
        return tuple(str(item) for item in value)
    if isinstance(value, dict):
        return tuple(sorted(str(key) for key, enabled in value.items() if enabled))
    return ()
