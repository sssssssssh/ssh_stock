"""Unit tests for fail-closed warmup reuse eligibility checks."""

from __future__ import annotations

from datetime import UTC, date, datetime
from types import SimpleNamespace

from app.services.warmup_reuse import resolve_recalculation_warmup_start


class _FakeDb:
    def __init__(
        self,
        *,
        dirty_id=None,
        warmup_dates=None,
        derived_results=None,
        boundary_counts=(10, 10),
        raw_timestamps=(None, None, None, None),
    ):
        self._dirty_id = dirty_id
        self._warmup_dates = warmup_dates if warmup_dates is not None else [date(2026, 1, 2)]
        self._derived_iter = iter(derived_results or [])
        self._scalar_iter = iter(
            [dirty_id, boundary_counts[0], boundary_counts[1], *raw_timestamps]
        )
        self.scalar_stmts: list[object] = []

    def scalar(self, _stmt):
        self.scalar_stmts.append(_stmt)
        return next(self._scalar_iter)

    def scalars(self, _stmt):
        return list(self._warmup_dates)

    def execute(self, _stmt):
        val = next(self._derived_iter)
        return SimpleNamespace(one=lambda: val)


def _call(db, **overrides):
    kwargs = dict(
        start=date(2026, 2, 1),
        end=date(2026, 2, 10),
        analysis_start=date(2025, 2, 1),
        mode="manual",
        dirty_ranges=[],
        strategy={"version": "test"},
        algo_version="v1",
        enabled=True,
    )
    kwargs.update(overrides)
    return resolve_recalculation_warmup_start(db, **kwargs)


def test_warmup_reuse_fails_closed_when_disabled_or_dirty_mode():
    d1 = _call(_FakeDb(), enabled=False)
    assert (d1.reused, d1.reason, d1.effective_start) == (
        False,
        "optimization_disabled",
        date(2025, 2, 1),
    )

    d2 = _call(_FakeDb(), mode="dirty_repair")
    assert (d2.reused, d2.reason) == (False, "dirty_repair_mode")

    d3 = _call(_FakeDb(), dirty_ranges=[object()])
    assert (d3.reused, d3.reason) == (False, "dirty_repair_mode")

    d4 = _call(_FakeDb(), analysis_start=date(2026, 2, 1))
    assert (d4.reused, d4.reason) == (False, "no_warmup_window")


def test_warmup_reuse_fails_closed_on_unresolved_dirty_or_incomplete_derived():
    db_dirty = _FakeDb(dirty_id=99)
    d1 = _call(db_dirty)
    assert (d1.reused, d1.reason) == (False, "unresolved_dirty_range")
    dirty_sql = str(db_dirty.scalar_stmts[0])
    assert "dirty_start_date <" in dirty_sql
    assert "dirty_end_date >=" in dirty_sql

    t0 = datetime(2026, 1, 31, 10, 0, tzinfo=UTC)
    d2 = _call(
        _FakeDb(
            warmup_dates=[date(2026, 1, 2), date(2026, 1, 3)],
            derived_results=[(2, t0), (1, t0)],
        )
    )
    assert (d2.reused, d2.reason) == (False, "incomplete_stock_factor_daily")


def test_warmup_reuse_fails_closed_on_boundary_mismatch_or_newer_raw():
    t0 = datetime(2026, 1, 31, 10, 0, tzinfo=UTC)
    t_newer = datetime(2026, 1, 31, 12, 0, tzinfo=UTC)
    all_derived = [(2, t0)] * 5

    d1 = _call(
        _FakeDb(
            warmup_dates=[date(2026, 1, 2), date(2026, 1, 3)],
            derived_results=all_derived,
            boundary_counts=(10, 9),
        )
    )
    assert (d1.reused, d1.reason) == (False, "boundary_row_count_mismatch")

    d2 = _call(
        _FakeDb(
            warmup_dates=[date(2026, 1, 2), date(2026, 1, 3)],
            derived_results=all_derived,
            boundary_counts=(10, 10),
            raw_timestamps=(t_newer, None, None, None),
        )
    )
    assert (d2.reused, d2.reason) == (False, "raw_newer_than_derived_stock_daily")


def test_warmup_reuse_succeeds_when_all_five_tables_verified_and_fresh():
    t_raw = datetime(2026, 1, 31, 8, 0, tzinfo=UTC)
    t_derived = datetime(2026, 1, 31, 10, 0, tzinfo=UTC)
    d = _call(
        _FakeDb(
            warmup_dates=[date(2026, 1, 2), date(2026, 1, 3)],
            derived_results=[(2, t_derived)] * 5,
            boundary_counts=(10, 10),
            raw_timestamps=(t_raw, t_raw, t_raw, t_raw),
        )
    )
    assert d.reused is True
    assert d.reason == "published_warmup_verified"
    assert d.effective_start == date(2026, 2, 1)
    assert d.warmup_days == 2
