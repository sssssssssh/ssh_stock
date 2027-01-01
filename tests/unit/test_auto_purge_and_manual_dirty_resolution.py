"""Regression tests for worker auto-purge and manual dirty-range resolution."""

from __future__ import annotations

from datetime import UTC, date, datetime
from types import SimpleNamespace
from unittest.mock import MagicMock

from app.services import job_worker, recalculation
from app.services.publication_retention import purge_terminal_publication_rows


def test_worker_auto_purge_noop_when_disabled(monkeypatch):
    monkeypatch.setattr(
        job_worker,
        "get_settings",
        lambda: SimpleNamespace(auto_purge_terminal_publication_rows_enabled=False),
    )
    called = []
    monkeypatch.setattr(
        "app.services.publication_retention.purge_terminal_publication_rows",
        lambda *a, **kw: called.append(kw),
    )
    assert job_worker._maybe_auto_purge_terminal_publication_rows(MagicMock(), "w-1") is None
    assert called == []


def test_worker_auto_purge_skips_when_preparing_active_or_no_rows(monkeypatch):
    monkeypatch.setattr(
        job_worker,
        "get_settings",
        lambda: SimpleNamespace(
            auto_purge_terminal_publication_rows_enabled=True,
            auto_purge_keep_published_latest=1,
        ),
    )
    calls = []

    def fake_purge_active(db, **kwargs):
        calls.append(kwargs)
        return {"active_preparing_count": 1, "publications_with_rows": 2}

    monkeypatch.setattr(
        "app.services.publication_retention.purge_terminal_publication_rows",
        fake_purge_active,
    )
    assert job_worker._maybe_auto_purge_terminal_publication_rows(MagicMock(), "w-1") is None
    assert len(calls) == 1 and calls[0]["dry_run"] is True

    calls.clear()

    def fake_purge_empty(db, **kwargs):
        calls.append(kwargs)
        return {"active_preparing_count": 0, "publications_with_rows": 0}

    monkeypatch.setattr(
        "app.services.publication_retention.purge_terminal_publication_rows",
        fake_purge_empty,
    )
    assert job_worker._maybe_auto_purge_terminal_publication_rows(MagicMock(), "w-1") is None
    assert len(calls) == 1 and calls[0]["dry_run"] is True


def test_worker_auto_purge_executes_batched_nonblocking_vacuum_and_handles_errors(monkeypatch):
    monkeypatch.setattr(
        job_worker,
        "get_settings",
        lambda: SimpleNamespace(
            auto_purge_terminal_publication_rows_enabled=True,
            auto_purge_keep_published_latest=1,
        ),
    )
    calls = []

    def fake_purge(db, **kwargs):
        calls.append(kwargs)
        if kwargs.get("dry_run"):
            return {"active_preparing_count": 0, "publications_with_rows": 3}
        return {"deleted_rows": 120_000, "batches": 3, "vacuum_mode": "VACUUM_ANALYZE"}

    monkeypatch.setattr(
        "app.services.publication_retention.purge_terminal_publication_rows",
        fake_purge,
    )
    result = job_worker._maybe_auto_purge_terminal_publication_rows(MagicMock(), "w-1")
    assert result == {"deleted_rows": 120_000, "batches": 3, "vacuum_mode": "VACUUM_ANALYZE"}
    assert len(calls) == 2
    assert calls[1]["dry_run"] is False
    assert calls[1]["reclaim_space"] is True
    assert calls[1]["vacuum_full"] is False
    assert calls[1]["keep_published_latest"] == 1

    # Errors in purge must never crash the worker loop.
    def fake_boom(*_a, **_kw):
        raise RuntimeError("transient db error")

    monkeypatch.setattr(
        "app.services.publication_retention.purge_terminal_publication_rows",
        fake_boom,
    )
    assert job_worker._maybe_auto_purge_terminal_publication_rows(MagicMock(), "w-1") is None
    assert callable(purge_terminal_publication_rows)


def test_manual_recalculation_resolves_covered_open_dirty_ranges(monkeypatch):
    covered_dirty = SimpleNamespace(id=101, status="OPEN")
    processing_batches: list[list[object]] = []
    resolved_batches: list[list[object]] = []

    monkeypatch.setattr(
        recalculation,
        "mark_dirty_ranges_processing",
        lambda _db, rows: processing_batches.append(list(rows)),
    )
    monkeypatch.setattr(
        recalculation,
        "mark_dirty_ranges_resolved",
        lambda _db, rows: resolved_batches.append(list(rows)),
    )
    monkeypatch.setattr(
        recalculation,
        "update_job",
        lambda *_a, **_kw: None,
    )
    monkeypatch.setattr(
        recalculation,
        "resolve_recalculation_warmup_start",
        lambda *_a, **_kw: SimpleNamespace(
            effective_start=date(2026, 12, 1),
            reused=True,
            reason="published_warmup_verified",
            warmup_days=250,
        ),
    )
    monkeypatch.setattr(
        recalculation,
        "require_recalculation_days",
        lambda *_a, **_kw: (date(2026, 12, 1),),
    )
    monkeypatch.setattr(
        recalculation,
        "validate_recalculation_raw_prerequisites",
        lambda *_a, **_kw: None,
    )
    monkeypatch.setattr(
        recalculation,
        "validate_cross_table_range",
        lambda *_a, **_kw: SimpleNamespace(
            has_error=False,
            as_metadata=lambda: {"cross_table_checked_days": 1},
        ),
    )
    monkeypatch.setattr(recalculation, "_stop_if_cancelled", lambda *_a, **_kw: False)
    monkeypatch.setattr(
        recalculation, "_factor_warmup_start", lambda *_a, **_kw: date(2025, 12, 1),
    )

    class _NoopSvc:
        def __init__(self, _db):
            pass

        def recalc(self, *_a, **_kw):
            return 1

    class _TrendSvc:
        def __init__(self, _db):
            pass

        def recalc(self, *_a, **_kw):
            return {"states": 1, "signals": 0}

    monkeypatch.setattr(recalculation, "TradeStatusService", _NoopSvc)
    monkeypatch.setattr(recalculation, "FactorService", _NoopSvc)
    monkeypatch.setattr(recalculation, "MarketService", _NoopSvc)
    monkeypatch.setattr(recalculation, "SectorService", _NoopSvc)
    monkeypatch.setattr(recalculation, "TrendService", _TrendSvc)
    monkeypatch.setattr(recalculation, "ThemeFactorService", _NoopSvc)
    monkeypatch.setattr(recalculation, "OpportunityService", _NoopSvc)
    monkeypatch.setattr(
        recalculation,
        "get_settings",
        lambda: SimpleNamespace(
            strategy={},
            opportunity_config={},
            algo_version="v1",
            recalculation_latency_optimization_enabled=True,
            factor_input_reuse_enabled=False,
        ),
    )

    class _FakeDb:
        info: dict[str, object] = {}

        def scalars(self, _stmt):
            return [covered_dirty]

        def scalar(self, _stmt):
            return date(2026, 12, 1)

        def rollback(self):
            return None

    job = SimpleNamespace(
        id="job-manual-1",
        job_type="recalculate",
        started_at=datetime(2026, 12, 29, 10, 0, tzinfo=UTC),
        execution_token="tok-1",
        job_metadata={},
    )
    recalculation.run_recalculation(
        _FakeDb(),
        job,
        start=date(2026, 12, 1),
        end=date(2026, 12, 25),
        evaluate_signals=False,
        mode="manual",
        dirty_ranges=[],
    )
    assert processing_batches == [[covered_dirty]]
    assert resolved_batches == [[covered_dirty]]
