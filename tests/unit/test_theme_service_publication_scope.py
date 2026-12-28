"""Regression tests for ThemeFactorService publication scope coverage."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

import pandas as pd
from app.services.theme import service as theme_service_module
from app.services.theme.service import ThemeFactorService


class _DummyDb:
    def commit(self) -> None:
        return None


def _run_partial_recalc(monkeypatch, *, active_workspace: object | None) -> list[str]:
    captured_filters: list[str] = []

    def fake_replace_slice_rows(db, model, payload, *, scope_filters, key_columns):
        captured_filters.extend(str(f) for f in scope_filters)
        return len(payload)

    monkeypatch.setattr(theme_service_module, "replace_slice_rows", fake_replace_slice_rows)
    monkeypatch.setattr(
        "app.services.data_publication.workspace",
        lambda _db: active_workspace,
    )
    monkeypatch.setattr(
        theme_service_module,
        "resolve_theme_memberships",
        lambda _db, _dates: SimpleNamespace(members=pd.DataFrame(), context_by_date={}),
    )
    monkeypatch.setattr(
        theme_service_module,
        "calculate_theme_factors",
        lambda **_kwargs: pd.DataFrame(
            [{"trade_date": date(2026, 12, 17), "theme_code": "THS001", "heat_score": 50.0}]
        ),
    )

    svc = ThemeFactorService.__new__(ThemeFactorService)
    svc.db = _DummyDb()
    svc.settings = SimpleNamespace(strategy={"version": "v1"}, opportunity_config={"version": "v2"})
    monkeypatch.setattr(
        svc,
        "_source_quality",
        lambda _s, _e: {
            date(2026, 12, 17): {"status": "PASS", "coverage_rate": 1.0},
            date(2026, 12, 18): {"status": "ERROR", "coverage_rate": 0.0},
        },
    )
    monkeypatch.setattr(
        svc,
        "_frame",
        lambda *_a, **_kw: pd.DataFrame([{"trade_date": date(2026, 12, 17)}]),
    )
    monkeypatch.setattr(
        svc,
        "_open_trade_dates",
        lambda *_a, **_kw: [date(2026, 12, 17), date(2026, 12, 18)],
    )
    monkeypatch.setattr(svc, "_factors", lambda *_a, **_kw: pd.DataFrame())
    monkeypatch.setattr(svc, "_pass_dates", lambda *_a, **_kw: set())

    count = svc.recalc(date(2026, 12, 1), date(2026, 12, 25))
    assert count == 1
    return captured_filters


def test_theme_recalc_records_full_range_scope_in_publication_workspace(monkeypatch):
    filters = _run_partial_recalc(monkeypatch, active_workspace=object())
    joined = " AND ".join(filters)
    assert "theme_factor_daily.trade_date >=" in joined
    assert "theme_factor_daily.trade_date <=" in joined


def test_theme_recalc_keeps_output_dates_filter_outside_publication_workspace(monkeypatch):
    filters = _run_partial_recalc(monkeypatch, active_workspace=None)
    joined = " AND ".join(filters)
    assert "theme_factor_daily.trade_date IN" in joined
