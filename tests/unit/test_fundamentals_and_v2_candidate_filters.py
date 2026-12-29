"""Unit tests for PIT stock_fina_indicator sync and V2 portfolio candidate filters."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from types import SimpleNamespace

import pandas as pd
import pytest
from app.core.portfolio_config import CandidateConfig
from app.services import fundamentals
from app.services.portfolio.candidates import (
    _passes_basic_filters,
    _passes_factor_filters,
    _passes_fina_filters,
)


def _base_candidate_cfg(**overrides) -> CandidateConfig:
    params = dict(
        source="STOCK_OPPORTUNITY_DAILY",
        allowed_stages=["RIGHT_SIDE_NEW", "TREND"],
        ranking_field="opportunity_score",
        ranking_direction="DESC",
        min_score=Decimal("70"),
        top_n=10,
    )
    params.update(overrides)
    return CandidateConfig(**params)


def test_quarterly_periods_and_normalize_fina_indicator_frame():
    assert fundamentals.quarterly_periods(2025, 2026) == [
        "20250331", "20250630", "20250930", "20251231",
        "20260331", "20260630", "20260930", "20261231",
    ]
    with pytest.raises(ValueError, match="start_year"):
        fundamentals.quarterly_periods(2026, 2025)

    frame = pd.DataFrame([
        {
            "ts_code": "000001.SZ", "end_date": "20260930", "ann_date": "20261028",
            "roe": 12.34, "roe_dt": "11.50", "netprofit_yoy": 15.2,
            "or_yoy": 8.1, "debt_to_assets": 45.0, "ocfps": 1.25,
            "grossprofit_margin": float("nan"), "profit_dedt": 1000000,
        },
        # Duplicate key overwrites cleanly; missing ann_date is dropped.
        {
            "ts_code": "000001.SZ", "end_date": "20260930", "ann_date": "20261028",
            "roe": 12.50, "roe_dt": "11.80", "netprofit_yoy": 16.0,
            "or_yoy": 8.5, "debt_to_assets": 44.5, "ocfps": 1.30,
            "grossprofit_margin": 32.1, "profit_dedt": 1050000,
        },
        {
            "ts_code": "000002.SZ", "end_date": "20260930", "ann_date": None,
            "roe": 5.0,
        },
    ])
    now = datetime(2026, 12, 29, 12, 0, tzinfo=UTC)
    rows = fundamentals.normalize_fina_indicator_frame(frame, now=now)
    assert len(rows) == 1
    assert rows[0]["ts_code"] == "000001.SZ"
    assert rows[0]["end_date"] == date(2026, 9, 30)
    assert rows[0]["ann_date"] == date(2026, 10, 28)
    assert rows[0]["roe_dt"] == Decimal("11.80")
    assert rows[0]["grossprofit_margin"] == Decimal("32.1")


def test_sync_fina_indicators_passes_conflict_columns(monkeypatch):
    captured: list[tuple[list[str], int]] = []

    def fake_upsert(_db, _model, rows, conflict_columns):
        captured.append((list(conflict_columns), len(rows)))
        return len(rows)

    monkeypatch.setattr(fundamentals, "upsert_rows", fake_upsert)

    class _FakeProvider:
        def get_fina_indicator(self, period: str) -> pd.DataFrame:
            return pd.DataFrame([
                {
                    "ts_code": "000001.SZ", "end_date": period, "ann_date": period,
                    "roe": 10.0, "roe_dt": 9.0,
                }
            ])

    class _FakeDb:
        def commit(self) -> None:
            return None

    res = fundamentals.sync_fina_indicators(
        _FakeDb(), _FakeProvider(), start_year=2026, end_year=2026,
    )
    assert res["periods"] == 4
    assert res["total_rows"] == 4
    assert all(cols == ["ts_code", "end_date", "ann_date"] for cols, _ in captured)


def test_load_pit_fundamentals_enforces_ann_date_lte_trade_date():
    from sqlalchemy.dialects import postgresql

    captured: list[str] = []

    class _FakeDb:
        def scalars(self, stmt):
            captured.append(str(stmt.compile(dialect=postgresql.dialect())))
            return SimpleNamespace(all=lambda: [])

    result = fundamentals.load_pit_fundamentals(_FakeDb(), date(2026, 10, 27), ["000001.SZ"])
    assert result == {}
    assert len(captured) == 1
    assert "stock_fina_indicator.ann_date <=" in captured[0]
    assert "DISTINCT ON (stock_fina_indicator.ts_code)" in captured[0]


def test_v2_factor_basic_and_pit_fina_filters_fail_closed():
    cfg = _base_candidate_cfg(
        min_rps120=Decimal("75"),
        max_ma20_extension=Decimal("0.08"),
        max_amount_ratio20=Decimal("2.5"),
        max_turnover_rate_f=Decimal("10"),
        require_positive_pe=True,
        max_pe_ttm=Decimal("80"),
        min_roe_dt=Decimal("5"),
        min_netprofit_yoy=Decimal("0"),
        min_or_yoy=Decimal("0"),
        max_debt_to_assets=Decimal("70"),
        require_positive_ocfps=True,
    )
    good_factor = SimpleNamespace(
        rps120=Decimal("82"), adj_close=Decimal("10.5"), ma20=Decimal("10.0"),
        amount_ratio20=Decimal("1.4"),
    )
    assert _passes_factor_filters(good_factor, cfg) is True
    assert _passes_factor_filters(None, cfg) is False
    assert _passes_factor_filters(
        SimpleNamespace(
            rps120=Decimal("74.9"), adj_close=Decimal("10.5"), ma20=Decimal("10.0"),
            amount_ratio20=Decimal("1.4"),
        ),
        cfg,
    ) is False
    assert _passes_factor_filters(
        SimpleNamespace(
            rps120=Decimal("85"), adj_close=Decimal("11.0"), ma20=Decimal("10.0"),
            amount_ratio20=Decimal("1.4"),
        ),
        cfg,
    ) is False

    good_basic = SimpleNamespace(turnover_rate_f=Decimal("4.2"), pe_ttm=Decimal("28.5"))
    assert _passes_basic_filters(good_basic, cfg) is True
    assert _passes_basic_filters(None, cfg) is False
    assert _passes_basic_filters(
        SimpleNamespace(turnover_rate_f=Decimal("12.0"), pe_ttm=Decimal("28.5")), cfg
    ) is False
    assert _passes_basic_filters(
        SimpleNamespace(turnover_rate_f=Decimal("4.2"), pe_ttm=Decimal("-5.0")), cfg
    ) is False

    good_fina = SimpleNamespace(
        roe_dt=Decimal("9.5"), netprofit_yoy=Decimal("12.0"), or_yoy=Decimal("6.5"),
        debt_to_assets=Decimal("42.0"), ocfps=Decimal("0.8"),
    )
    assert _passes_fina_filters(good_fina, cfg) is True
    assert _passes_fina_filters(None, cfg) is False
    assert _passes_fina_filters(
        SimpleNamespace(
            roe_dt=None, netprofit_yoy=Decimal("12.0"), or_yoy=Decimal("6.5"),
            debt_to_assets=Decimal("42.0"), ocfps=Decimal("0.8"),
        ),
        cfg,
    ) is False
    assert _passes_fina_filters(
        SimpleNamespace(
            roe_dt=Decimal("9.5"), netprofit_yoy=Decimal("12.0"), or_yoy=Decimal("6.5"),
            debt_to_assets=Decimal("42.0"), ocfps=Decimal("-0.1"),
        ),
        cfg,
    ) is False
