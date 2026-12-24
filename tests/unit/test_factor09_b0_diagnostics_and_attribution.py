"""Batch B0-R1 unit tests for 09-08 attribution, timing, and 09-05/09-06 diagnostics."""

from contextlib import ExitStack
from datetime import date
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest
from app.repositories.job_run import update_job
from app.services import data_publication as pub
from app.services import job_execution as je
from app.services.calculation_policy import ExecutionPolicy
from app.services.execution_diagnostics import ExecutionDiagnostics, active_diagnostics
from app.services.job_execution import (
    Execution,
    JobCancelled,
    JobExecutionUnconfirmed,
    JobOwnershipLost,
    current_execution,
)
from app.services.recalculation import run_recalculation
from sqlalchemy.dialects import postgresql
from sqlalchemy.exc import OperationalError
from sqlalchemy.sql.dml import Update


def _fake_timeout_error(sqlstate="57014", primary="canceling statement due to statement timeout"):
    diag = SimpleNamespace(message_primary=primary)
    orig = SimpleNamespace(sqlstate=sqlstate, diag=diag)
    return OperationalError("SELECT 1", {}, orig)


def _run_recalc_with_mocks(
    *,
    start=date(2025, 3, 1),
    end=date(2025, 3, 31),
    signal_exc=None,
    update_job_side_effect=None,
    initial_db_info=None,
):
    db = MagicMock()
    db.info = dict(initial_db_info or {})
    job = SimpleNamespace(
        id=uuid4(),
        status="RUNNING",
        execution_token=uuid4(),
        worker_id="w-1",
        job_metadata={},
        target_trade_date=end,
        parent_job_id=None,
    )
    recorded_updates = []

    def fake_update_job(db_arg, job_arg, **kwargs):
        if update_job_side_effect is not None:
            return update_job_side_effect(db_arg, job_arg, kwargs, recorded_updates)
        recorded_updates.append(kwargs)
        return job_arg

    fake_quality = SimpleNamespace(has_error=False, as_metadata=lambda: {"quality": "ok"})
    fake_settings = SimpleNamespace(
        strategy={"benchmark": {"primary": "000300.SH"}},
        opportunity_config={"version": "v1"},
    )

    with (
        patch("app.services.recalculation.get_settings", return_value=fake_settings),
        patch("app.services.recalculation.checkpoint"),
        patch("app.services.recalculation.require_recalculation_days"),
        patch("app.services.recalculation._factor_warmup_start", return_value=start),
        patch("app.services.recalculation.validate_recalculation_raw_prerequisites"),
        patch("app.services.recalculation.effective_flag", return_value=False),
        patch("app.services.recalculation._stop_if_cancelled", return_value=False),
        patch("app.services.recalculation.TradeStatusService") as ts_cls,
        patch("app.services.recalculation.FactorService") as fac_cls,
        patch("app.services.recalculation.MarketService") as mkt_cls,
        patch("app.services.recalculation.SectorService") as sec_cls,
        patch("app.services.recalculation.ThemeFactorService") as thm_cls,
        patch("app.services.recalculation.TrendService") as trd_cls,
        patch("app.services.recalculation.OpportunityService") as opp_cls,
        patch("app.services.recalculation.validate_cross_table_range", return_value=fake_quality),
        patch("app.services.recalculation.SignalEvaluationService") as sig_cls,
        patch("app.services.recalculation.update_job", side_effect=fake_update_job),
    ):
        ts_cls.return_value.recalc.return_value = 10
        fac_cls.return_value.recalc.return_value = 10
        mkt_cls.return_value.recalc.return_value = 1
        sec_cls.return_value.recalc.return_value = 1
        thm_cls.return_value.recalc.return_value = 1
        trd_cls.return_value.recalc.return_value = {"states": 10, "signals": 2}
        opp_cls.return_value.recalc.return_value = 10
        if signal_exc is not None:
            sig_cls.return_value.evaluate.side_effect = signal_exc
        else:
            sig_cls.return_value.evaluate.return_value = {"evaluated": 2}

        with pytest.raises(BaseException) as exc_info:
            run_recalculation(db, job, start, end, evaluate_signals=True)
    return exc_info.value, recorded_updates


def _real_terminal_route(point):
    """Exercise the real update_job -> finish_publication -> CAS -> commit path."""
    def route(db, job, kw, updates):
        if kw.get("status") != "SUCCESS":
            updates.append(kw)
            return job
        ws = SimpleNamespace(job_id=job.id, token=job.execution_token, ready=True)
        ledger = SimpleNamespace(execution_token=ws.token, state="PREPARING", identity="test")
        ex = _fake_timeout_error()
        owner = SimpleNamespace(execution_token=ws.token, status="RUNNING", cancel_requested=False)
        db.get.return_value = ledger
        if point == "ledger_read":
            db.get.side_effect = ex
        if point == "post_commit_refresh":
            db.refresh.side_effect = ex
        scalars = [
            ex if point == "early_count" else 1,
            ex if point == "owner_sql" else owner,
        ] + [1] * len(pub.REGISTRY) + [
            True if point == "base_changed" else False,
        ] + [False] * (len(pub.REGISTRY) - 1)
        db.scalar.side_effect = iter(scalars)
        db.get_bind.return_value.dialect = postgresql.dialect()
        if point == "ledger_flush":
            db.flush.side_effect = ex
        budget_calls = {"n": 0}

        def execute(stmt, *args, **kwargs):
            sql = str(stmt)
            if point == "terminal_cas" and isinstance(stmt, Update):
                raise ex
            if point == "tombstone_delete" and "DELETE FROM public." in sql:
                raise ex
            if point == "final_budget" and "set_config('statement_timeout'" in sql:
                budget_calls["n"] += 1
                # 10 counts + 40 table ops + 1 signal cascade + 1 preimage_source_ref = 52 prior
                if budget_calls["n"] >= 53:
                    raise ex
            return SimpleNamespace(rowcount=1)

        db.execute.side_effect = execute
        if point == "commit":
            db.commit.side_effect = ex
        tok = current_execution.set(Execution(job.id, job.worker_id, ws.token, None))
        try:
            with ExitStack() as s:
                for mod, key, val in (
                    (je, "checkpoint", None),
                    (pub, "checkpoint", None),
                    (pub, "workspace", ws),
                    (pub, "_verify_candidate", None),
                    (pub, "data_queue_identity", "test"),
                ):
                    s.enter_context(patch.object(mod, key, return_value=val))
                if point == "dirty_finish":
                    s.enter_context(
                        patch.object(pub, "_finish_publication_dirty", side_effect=ex)
                    )
                else:
                    s.enter_context(
                        patch.object(pub, "_finish_publication_dirty", return_value=None)
                    )
                s.enter_context(
                    patch.object(
                        pub,
                        "scheduler_setting",
                        side_effect=lambda name, default: (
                            1
                            if name == "data_publish_max_rows" and point == "row_limit"
                            else default
                        ),
                    )
                )
                return update_job(db, job, **kw)
        finally:
            current_execution.reset(tok)

    return route


@pytest.mark.parametrize(
    ("point", "exp_stage", "exp_op", "exp_table", "exp_pub_res"),
    [
        ("ledger_read", "publication", "ledger_read", None, "ABORTED"),
        ("early_count", "publication", "entry_candidate_check", None, "ABORTED"),
        ("owner_sql", "publication", "owner_lock_verify", None, "ABORTED"),
        ("ledger_flush", "publication", "ledger_flush", None, "ABORTED"),
        ("row_limit", "publication", "row_budget_check", None, "ABORTED"),
        ("base_changed", "publication", "base_compare", "stock_trade_status_daily", "ABORTED"),
        (
            "tombstone_delete", "publication", "tombstone_delete",
            "stock_trade_status_daily", "ABORTED",
        ),
        ("dirty_finish", "publication", "dirty_finish", None, "ABORTED"),
        ("final_budget", "publication", "final_budget_check", None, "ABORTED"),
        ("terminal_cas", "finalize", "terminal_cas", None, "UNCOMMITTED_ROLLED_BACK"),
        ("commit", "finalize", "commit", None, "COMMIT_FAILED_ROLLED_BACK"),
    ],
)
def test_b0_r1_real_terminal_path_fault_attribution_matrix(
    point, exp_stage, exp_op, exp_table, exp_pub_res,
):
    _, updates = _run_recalc_with_mocks(update_job_side_effect=_real_terminal_route(point))
    failed = [u for u in updates if u.get("status") == "FAILED"]
    assert len(failed) == 1
    meta = failed[0]["metadata"]
    assert meta["failed_stage"] == exp_stage
    assert meta.get("failed_operation") == exp_op
    assert meta.get("failed_table") == exp_table
    assert meta.get("publication_result") == exp_pub_res
    assert meta.get("publication_result") != "PUBLISHED"
    assert meta["last_completed_stage"] == "signal_eval"


def test_b0_r1_cross_month_updates_last_completed_full_range():
    _, updates = _run_recalc_with_mocks(
        start=date(2025, 1, 1),
        end=date(2025, 3, 31),
        update_job_side_effect=_real_terminal_route("tombstone_delete"),
    )
    failed = [u for u in updates if u.get("status") == "FAILED"]
    assert len(failed) == 1
    meta = failed[0]["metadata"]
    assert meta["last_completed_stage"] == "signal_eval"
    assert meta["last_completed_start"] == "2025-01-01"
    assert meta["last_completed_end"] == "2025-03-31"


def test_b0_r1_signal_eval_failure_stays_signal_eval_and_ignores_stale_session_ctx():
    stale_ctx = {
        "publication_failure_context": {
            "job_id": str(uuid4()),
            "entered_publication": True,
            "operation": "tombstone_delete",
            "table_name": "stock_state_daily",
            "publication_result": "ABORTED",
        }
    }
    _, updates = _run_recalc_with_mocks(
        signal_exc=_fake_timeout_error(),
        initial_db_info=stale_ctx,
    )
    failed = [u for u in updates if u.get("status") == "FAILED"]
    assert len(failed) == 1
    meta = failed[0]["metadata"]
    assert meta["failed_stage"] == "signal_eval"
    assert meta.get("failed_operation") is None


def test_b0_r1_child_job_cas_and_commit_disconnect_and_cancel_semantics():
    # Child job failure in terminal_cas is finalize / PARENT_OWNED, never publication / PUBLISHED
    def child_fail(db_arg, job_arg, kwargs, updates):
        if kwargs.get("status") == "SUCCESS":
            db_arg.info["terminal_failure_context"] = {
                "job_id": str(job_arg.id),
                "stage": "finalize",
                "operation": "terminal_cas",
                "publication_result": "PARENT_OWNED",
            }
            raise _fake_timeout_error()
        updates.append(kwargs)
        return job_arg

    exc, updates = _run_recalc_with_mocks(update_job_side_effect=child_fail)
    assert isinstance(exc, OperationalError)
    failed = [u for u in updates if u.get("status") == "FAILED"]
    assert failed[0]["metadata"]["failed_stage"] == "finalize"
    assert failed[0]["metadata"]["publication_result"] == "PARENT_OWNED"

    # CAS JobOwnershipLost propagates without racing FAILED write
    def cas_lost(db_arg, job_arg, kwargs, updates):
        if kwargs.get("status") == "SUCCESS":
            raise JobOwnershipLost("JOB_OWNERSHIP_LOST")
        updates.append(kwargs)
        return job_arg

    exc, updates = _run_recalc_with_mocks(update_job_side_effect=cas_lost)
    assert isinstance(exc, JobOwnershipLost)
    assert not any(u.get("status") == "FAILED" for u in updates)

    # Commit disconnect raises JobExecutionUnconfirmed and keeps slot occupied
    def commit_lost(db_arg, job_arg, kwargs, updates):
        if kwargs.get("status") == "SUCCESS":
            err = OperationalError("COMMIT", {}, SimpleNamespace(sqlstate="08006"))
            err.connection_invalidated = True
            raise err
        updates.append(kwargs)
        return job_arg

    tok = current_execution.set(Execution(uuid4(), "w-1", uuid4(), None))
    try:
        exc, updates = _run_recalc_with_mocks(update_job_side_effect=commit_lost)
    finally:
        current_execution.reset(tok)
    assert isinstance(exc, JobExecutionUnconfirmed)
    assert not any(u.get("status") == "FAILED" for u in updates)

    # Cancel during publish propagates without FAILED overwrite
    def cancel_in_pub(db_arg, job_arg, kwargs, updates):
        if kwargs.get("status") == "SUCCESS":
            raise JobCancelled("JOB_CANCEL_REQUESTED")
        updates.append(kwargs)
        return job_arg

    exc, updates = _run_recalc_with_mocks(update_job_side_effect=cancel_in_pub)
    assert isinstance(exc, JobCancelled)
    assert not any(u.get("status") == "FAILED" for u in updates)


def test_b0_r1_post_commit_refresh_and_terminal_errors_do_not_write_failed_or_dirty():
    # Post-commit db.refresh() timeout: commit already succeeded, error stays visible,
    # NO FAILED update_job, NO mark_dirty_ranges_failed!
    with patch("app.services.recalculation.mark_dirty_ranges_failed") as dirty_fail_mock:
        exc, updates = _run_recalc_with_mocks(
            update_job_side_effect=_real_terminal_route("post_commit_refresh"),
        )
    assert isinstance(exc, OperationalError)
    assert not any(u.get("status") == "FAILED" for u in updates)
    dirty_fail_mock.assert_not_called()

    # Post-commit terminal() exception also preserves committed SUCCESS without FAILED write
    def route_terminal_err(db, job, kw, updates):
        if kw.get("status") != "SUCCESS":
            updates.append(kw)
            return job
        ws = SimpleNamespace(job_id=job.id, token=job.execution_token, ready=True)
        ledger = SimpleNamespace(execution_token=ws.token, state="PREPARING", identity="test")
        owner = SimpleNamespace(execution_token=ws.token, status="RUNNING", cancel_requested=False)
        db.get.return_value = ledger
        db.scalar.side_effect = iter(
            [1, owner] + [1] * len(pub.REGISTRY) + [False] * len(pub.REGISTRY)
        )
        db.get_bind.return_value.dialect = postgresql.dialect()
        db.execute.return_value = SimpleNamespace(rowcount=1)
        tok = current_execution.set(Execution(job.id, job.worker_id, ws.token, None))
        try:
            with ExitStack() as s:
                for mod, key, val in (
                    (je, "checkpoint", None),
                    (pub, "checkpoint", None),
                    (pub, "workspace", ws),
                    (pub, "_verify_candidate", None),
                    (pub, "data_queue_identity", "test"),
                    (pub, "_finish_publication_dirty", None),
                ):
                    s.enter_context(patch.object(mod, key, return_value=val))
                s.enter_context(
                    patch(
                        "app.services.performance_diagnostics.terminal",
                        side_effect=RuntimeError("terminal hook failed"),
                    )
                )
                return update_job(db, job, **kw)
        finally:
            current_execution.reset(tok)

    with patch("app.services.recalculation.mark_dirty_ranges_failed") as dirty_fail_mock:
        exc, updates = _run_recalc_with_mocks(update_job_side_effect=route_terminal_err)
    assert isinstance(exc, RuntimeError)
    assert not any(u.get("status") == "FAILED" for u in updates)
    dirty_fail_mock.assert_not_called()


def test_b0_r1_post_commit_observation_error_does_not_fail_committed_success():
    db = MagicMock()
    db.info = {}
    job = SimpleNamespace(
        id=uuid4(),
        status="RUNNING",
        execution_token=uuid4(),
        worker_id="w-1",
        job_metadata={},
        target_trade_date=date(2025, 3, 31),
        parent_job_id=None,
    )
    db.execute.return_value = SimpleNamespace(rowcount=1)
    broken_diag = MagicMock()
    broken_diag.record_publication_statement.side_effect = RuntimeError("diag boom")

    tok = current_execution.set(Execution(job.id, job.worker_id, job.execution_token, None))
    dtok = active_diagnostics.set(broken_diag)
    try:
        with (
            patch.object(je, "checkpoint", return_value=None),
            patch.object(pub, "workspace", return_value=None),
            patch.object(pub, "finish_publication", return_value={"state": "PUBLISHED"}),
        ):
            res = update_job(db, job, status="SUCCESS", step="200 complete")
    finally:
        active_diagnostics.reset(dtok)
        current_execution.reset(tok)
    assert res is job
    assert db.commit.call_count == 1
    assert "terminal_failure_context" not in db.info


def test_b0_r1_policy_stages_by_kind_and_mutually_exclusive_substeps_and_scopes():
    policy = ExecutionPolicy()
    policy._record = {"schema_version": "test"}
    policy.source = {"commit": "a" * 40}
    policy.source_diagnostics = {}
    policy.failure = None
    policy.reads = {}
    policy.driver_reads = {}
    policy.sql = {}
    policy.stages = {}
    policy.stages_by_kind = {}
    policy.started = 0.0

    policy.observe_stage("stock_factor_daily", "reconcile", 0.5, False)
    policy.observe_stage("stock_factor_daily", "candidate", 12.5, False)
    snap = policy.snapshot()
    assert snap["stages"]["stock_factor_daily"]["calls"] == 2
    assert snap["stages_by_kind"]["stock_factor_daily:reconcile"]["seconds"] == pytest.approx(0.5)
    assert snap["stages_by_kind"]["stock_factor_daily:candidate"]["seconds"] == pytest.approx(12.5)

    diag = ExecutionDiagnostics()
    diag.record_publication_statement(
        operation="verify_candidate",
        table_name=None,
        remaining_budget_ms_before=None,
        elapsed_ms=10.0,
        row_count=None,
        outcome="ok",
        sqlstate=None,
    )
    diag.record_publication_statement(
        operation="tombstone_delete",
        table_name="stock_state_daily",
        remaining_budget_ms_before=123456,
        elapsed_ms=42.5,
        row_count=-1,
        outcome="ok",
        sqlstate=None,
    )
    diag.record_candidate_substep("stock_trade_status_daily", "lookup_json_encode", 0.01, rows=500)
    diag.record_candidate_substep(
        "stock_trade_status_daily",
        "lookup_db_execute",
        0.15,
        rows=500,
        error=RuntimeError("boom"),
    )
    dsnap = diag.snapshot()
    assert dsnap["publication_statements"][0]["scope"] == "operation_group"
    assert dsnap["publication_statements"][1]["scope"] == "single_statement"
    assert dsnap["publication_statements"][1]["row_count"] is None
    sub = dsnap["candidate_breakdown"]["stock_trade_status_daily"]
    assert sub["lookup_json_encode"]["failures"] == 0
    assert sub["lookup_db_execute"]["failures"] == 1
    assert sub["lookup_db_execute"]["last_error_class"] == "RuntimeError"
