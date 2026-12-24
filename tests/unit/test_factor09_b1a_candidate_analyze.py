"""RED/GREEN unit tests for BIZ-PERF-FACTOR-09-B1-A-IMPL-01:
- Opt-in switch (default False) + ExecutionPolicy V5 freeze/guard/backward compatibility.
- Narrow scope guard (root recalculate, stock_trade_status_daily, >=10k with remaining rows).
- Raw SAVEPOINT (no Session.begin_nested() / implicit flush), non-widening timeout cap,
  explicit timeout restoration before RELEASE SAVEPOINT.
- Whitelisted error recovery (LOCK_TIMEOUT / STATEMENT_TIMEOUT only); strict propagation of
  user cancel, unknown 57014, disconnect, permission error, ownership loss, restore failure.
- Cross-job / reused-session counter & flag isolation.
"""

from __future__ import annotations

import uuid
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from app.core.config import Settings
from app.models.market_data import StockFactorDaily, StockTradeStatusDaily
from app.services import calculation_policy as cp
from app.services import data_publication as dp
from app.services.job_execution import (
    Execution,
    JobCancelled,
    JobOwnershipLost,
    current_execution,
)
from sqlalchemy.exc import OperationalError


def _fake_settings(**overrides):
    base = dict(
        factor_input_reuse_enabled=False,
        raw_preflight_batch_enabled=False,
        factor_cpu_optimization_enabled=False,
        source_verify_optimization_enabled=False,
        publication_candidate_lookup_optimization_enabled=False,
        recalculation_latency_optimization_enabled=False,
        publication_candidate_analyze_enabled=False,
    )
    base.update(overrides)
    return SimpleNamespace(**base)


def _fake_source():
    return {
        "source_sha256": "a" * 64,
        "commit_sha": "b" * 40,
        "worktree": "CLEAN",
    }


def _make_pg_error(sqlstate: str | None, message_primary: str | None):
    orig = Exception(message_primary or "pg error")
    if sqlstate is not None:
        orig.sqlstate = sqlstate
    if message_primary is not None:
        orig.diag = SimpleNamespace(message_primary=message_primary)
    return OperationalError("ANALYZE public.data_publication_row", {}, orig)


class _FakeConn:
    """Tracks raw SQL statements executed on the connection without touching a real DB."""

    def __init__(
        self,
        *,
        lock_timeout: str = "5s",
        statement_timeout: str = "5min",
        analyze_error: Exception | None = None,
        restore_error: Exception | None = None,
    ):
        self.dialect = SimpleNamespace(name="postgresql")
        self.lock_timeout = lock_timeout
        self.statement_timeout = statement_timeout
        self.analyze_error = analyze_error
        self.restore_error = restore_error
        self.statements: list[tuple[str, dict | None]] = []
        self._in_savepoint = False
        self._analyze_done = False

    def execute(self, stmt, params=None):
        sql = str(stmt).strip()
        self.statements.append((sql, dict(params) if params else None))
        if sql.startswith("SELECT current_setting('lock_timeout')"):
            res = MagicMock()
            res.one.return_value = (self.lock_timeout, self.statement_timeout)
            return res
        if sql.startswith("SAVEPOINT "):
            self._in_savepoint = True
            return MagicMock()
        if sql.startswith("SELECT set_config('lock_timeout'"):
            if self._analyze_done and self.restore_error is not None:
                raise self.restore_error
            if params:
                self.lock_timeout = params["lock"]
                self.statement_timeout = params["stmt"]
            return MagicMock()
        if sql == "ANALYZE public.data_publication_row":
            if self.analyze_error is not None:
                raise self.analyze_error
            self._analyze_done = True
            return MagicMock()
        if sql.startswith("ROLLBACK TO SAVEPOINT "):
            self._in_savepoint = False
            return MagicMock()
        if sql.startswith("RELEASE SAVEPOINT "):
            self._in_savepoint = False
            return MagicMock()
        return MagicMock()


def _make_workspace(
    *,
    conn: _FakeConn,
    job_type: str = "recalculate",
    parent_job_id=None,
    ready: bool = True,
):
    job_id = uuid.uuid4()
    token = uuid.uuid4()
    job = SimpleNamespace(
        id=job_id,
        execution_token=token,
        job_type=job_type,
        parent_job_id=parent_job_id,
    )
    db = MagicMock()
    db.info = {"calculation_job_id": job_id}
    db.get_bind.return_value = MagicMock()
    db.connection.return_value = conn
    ws = dp.PublicationWorkspace(db, job)
    ws.ready = ready
    return ws, job, db


# ---------------------------------------------------------------------------
# 1. Config & ExecutionPolicy V5 switch tests
# ---------------------------------------------------------------------------


def test_default_switch_is_false_and_env_parsed(monkeypatch):
    monkeypatch.delenv("PUBLICATION_CANDIDATE_ANALYZE_ENABLED", raising=False)
    s = Settings(_env_file=None)
    assert s.publication_candidate_analyze_enabled is False

    monkeypatch.setenv("PUBLICATION_CANDIDATE_ANALYZE_ENABLED", "true")
    s_on = Settings(_env_file=None)
    assert s_on.publication_candidate_analyze_enabled is True


def test_execution_policy_v5_freeze_guard_and_v4_compat():
    src = _fake_source()
    job = SimpleNamespace(id=uuid.uuid4(), job_metadata={}, target_trade_date=None)

    s_on = _fake_settings(publication_candidate_analyze_enabled=True)
    policy = cp.ExecutionPolicy.freeze(job, s_on, source=src)
    assert policy.record["schema_version"] == cp.EXECUTION_SCHEMA_V5
    assert policy.record["publication_candidate_analyze_enabled"] is True

    # Runtime flip must raise OPTIMIZATION_FLAGS_CHANGED
    s_off = _fake_settings(publication_candidate_analyze_enabled=False)
    with pytest.raises(cp.PolicyChanged) as exc_info:
        policy.guard(s_off)
    assert exc_info.value.reason == "OPTIMIZATION_FLAGS_CHANGED"

    # Historical V4 record (no publication_candidate_analyze_enabled) is accepted when OFF
    v4_job = SimpleNamespace(
        id=uuid.uuid4(),
        target_trade_date=None,
        job_metadata={
            "calculation_execution": {
                "schema_version": cp.EXECUTION_SCHEMA_V4,
                "job_id": None,  # filled below
                "root_job_id": None,
                "flags": {k: False for k in cp.FLAGS},
                "source_verify_optimization_enabled": False,
                "publication_candidate_lookup_optimization_enabled": False,
                "recalculation_latency_optimization_enabled": False,
                "source": src,
                "commit_status": "LOCAL_HEAD_WITH_ACTUAL_SOURCE_DIGEST",
                "request": {},
            }
        },
    )
    v4_job.job_metadata["calculation_execution"]["job_id"] = str(v4_job.id)
    v4_job.job_metadata["calculation_execution"]["root_job_id"] = str(v4_job.id)
    pol_v4 = cp.ExecutionPolicy.freeze(v4_job, s_off, source=src)
    assert pol_v4.record["schema_version"] == cp.EXECUTION_SCHEMA_V4

    # Historical V4 record must be REJECTED if switch is turned ON
    with pytest.raises(cp.PolicyChanged) as exc_v4:
        cp.ExecutionPolicy.freeze(v4_job, s_on, source=src)
    assert exc_v4.value.reason == "JOB_FROZEN_IDENTITY_MISMATCH"


# ---------------------------------------------------------------------------
# 2. Scope guards: OFF, no identity, wrong table, child job, no remaining rows
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "case",
    ["switch_off", "no_exec_identity", "wrong_table", "child_job", "non_recalc", "no_remaining"],
)
def test_scope_guards_prevent_analyze(case):
    conn = _FakeConn()
    ws, job, db = _make_workspace(
        conn=conn,
        job_type="ingest" if case == "non_recalc" else "recalculate",
        parent_job_id=uuid.uuid4() if case == "child_job" else None,
    )
    table = (
        StockFactorDaily.__tablename__
        if case == "wrong_table"
        else StockTradeStatusDaily.__tablename__
    )
    has_more = case != "no_remaining"
    enabled = case != "switch_off"

    tok = None
    if case != "no_exec_identity":
        tok = current_execution.set(Execution(job.id, "w-1", job.execution_token, MagicMock()))
    try:
        with (
            patch(
                "app.services.calculation_policy.candidate_analyze_opt_enabled",
                return_value=enabled,
            ),
            patch("app.services.data_publication.checkpoint") as mock_cp,
        ):
            ws._maybe_analyze_trade_status_candidates(
                table_name=table,
                source_id=job.id,
                batch_rows=10_000,
                has_remaining_batches=has_more,
            )
            mock_cp.assert_not_called()
    finally:
        if tok is not None:
            current_execution.reset(tok)

    assert conn.statements == []
    db.begin_nested.assert_not_called()
    db.flush.assert_not_called()


# ---------------------------------------------------------------------------
# 3. ON success: non-default timeouts, non-widening cap, explicit restore, single attempt
# ---------------------------------------------------------------------------


def test_on_success_restores_non_default_timeouts_and_never_retries():
    conn = _FakeConn(lock_timeout="3s", statement_timeout="120s")
    ws, job, db = _make_workspace(conn=conn)
    tok = current_execution.set(Execution(job.id, "w-1", job.execution_token, MagicMock()))
    try:
        with (
            patch(
                "app.services.calculation_policy.candidate_analyze_opt_enabled",
                return_value=True,
            ),
            patch("app.services.data_publication.checkpoint") as mock_cp,
        ):
            # First 5000 rows -> below threshold
            ws._maybe_analyze_trade_status_candidates(
                table_name="stock_trade_status_daily",
                source_id=job.id,
                batch_rows=5_000,
                has_remaining_batches=True,
            )
            assert conn.statements == []

            # Next 5000 rows -> reaches 10,000 with remaining batches -> triggers ONCE
            ws._maybe_analyze_trade_status_candidates(
                table_name="stock_trade_status_daily",
                source_id=job.id,
                batch_rows=5_000,
                has_remaining_batches=True,
            )
            assert mock_cp.call_count == 2  # before and after ANALYZE
            mock_cp.assert_called_with()

            # Subsequent batch -> must NOT trigger a second time
            stmt_count_after_first = len(conn.statements)
            ws._maybe_analyze_trade_status_candidates(
                table_name="stock_trade_status_daily",
                source_id=job.id,
                batch_rows=500,
                has_remaining_batches=True,
            )
            assert len(conn.statements) == stmt_count_after_first
    finally:
        current_execution.reset(tok)

    # Sequence: read -> SAVEPOINT -> set 200ms/5000ms -> ANALYZE -> restore -> RELEASE
    set_cfg_sql = (
        "SELECT set_config('lock_timeout', :lock, true), "
        "set_config('statement_timeout', :stmt, true)"
    )
    sqls = [s for s, _ in conn.statements]
    assert sqls == [
        "SELECT current_setting('lock_timeout'), current_setting('statement_timeout')",
        f"SAVEPOINT {dp.CANDIDATE_ANALYZE_SAVEPOINT}",
        set_cfg_sql,
        "ANALYZE public.data_publication_row",
        set_cfg_sql,
        f"RELEASE SAVEPOINT {dp.CANDIDATE_ANALYZE_SAVEPOINT}",
    ]
    assert conn.statements[2][1] == {"lock": "200ms", "stmt": "5000ms"}
    assert conn.statements[4][1] == {"lock": "3s", "stmt": "120s"}
    assert conn.lock_timeout == "3s"
    assert conn.statement_timeout == "120s"
    db.begin_nested.assert_not_called()
    db.flush.assert_not_called()


def test_on_success_never_widens_stricter_existing_timeouts():
    conn = _FakeConn(lock_timeout="50ms", statement_timeout="1s")
    ws, job, _ = _make_workspace(conn=conn)
    tok = current_execution.set(Execution(job.id, "w-1", job.execution_token, MagicMock()))
    try:
        with (
            patch(
                "app.services.calculation_policy.candidate_analyze_opt_enabled",
                return_value=True,
            ),
            patch("app.services.data_publication.checkpoint"),
        ):
            ws._maybe_analyze_trade_status_candidates(
                table_name="stock_trade_status_daily",
                source_id=job.id,
                batch_rows=10_000,
                has_remaining_batches=True,
            )
    finally:
        current_execution.reset(tok)

    # Must clamp to stricter outer budget (50ms / 1000ms), never relax to 200ms / 5000ms
    assert conn.statements[2][1] == {"lock": "50ms", "stmt": "1000ms"}
    assert conn.statements[4][1] == {"lock": "50ms", "stmt": "1s"}


# ---------------------------------------------------------------------------
# 4. Whitelisted recoverable timeouts vs non-recoverable errors
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("sqlstate", "primary"),
    [
        ("55P03", "canceling statement due to lock timeout"),
        ("57014", "canceling statement due to statement timeout"),
    ],
)
def test_whitelisted_timeout_rolls_back_savepoint_and_continues_without_retry(sqlstate, primary):
    err = _make_pg_error(sqlstate, primary)
    conn = _FakeConn(lock_timeout="5s", statement_timeout="5min", analyze_error=err)
    ws, job, db = _make_workspace(conn=conn)
    tok = current_execution.set(Execution(job.id, "w-1", job.execution_token, MagicMock()))
    try:
        with (
            patch(
                "app.services.calculation_policy.candidate_analyze_opt_enabled",
                return_value=True,
            ),
            patch("app.services.data_publication.checkpoint") as mock_cp,
        ):
            ws._maybe_analyze_trade_status_candidates(
                table_name="stock_trade_status_daily",
                source_id=job.id,
                batch_rows=10_000,
                has_remaining_batches=True,
            )
            assert mock_cp.call_count == 2  # pre-check + post-rollback liveness/cancel check
            # Must NOT retry on subsequent batches
            n_before = len(conn.statements)
            ws._maybe_analyze_trade_status_candidates(
                table_name="stock_trade_status_daily",
                source_id=job.id,
                batch_rows=500,
                has_remaining_batches=True,
            )
            assert len(conn.statements) == n_before
    finally:
        current_execution.reset(tok)

    sqls = [s for s, _ in conn.statements]
    assert f"ROLLBACK TO SAVEPOINT {dp.CANDIDATE_ANALYZE_SAVEPOINT}" in sqls
    assert f"RELEASE SAVEPOINT {dp.CANDIDATE_ANALYZE_SAVEPOINT}" in sqls
    db.begin_nested.assert_not_called()


@pytest.mark.parametrize(
    ("label", "err"),
    [
        ("user_cancel_57014", _make_pg_error("57014", "canceling statement due to user request")),
        ("unknown_57014", _make_pg_error("57014", "some unknown cancellation reason")),
        ("missing_diag_57014", _make_pg_error("57014", None)),
        (
            "disconnect_no_sqlstate",
            _make_pg_error(None, "server closed the connection unexpectedly"),
        ),
        (
            "permission_denied",
            _make_pg_error("42501", "permission denied for table data_publication_row"),
        ),
    ],
)
def test_non_whitelisted_errors_propagate_immediately(label, err):
    conn = _FakeConn(analyze_error=err)
    ws, job, _ = _make_workspace(conn=conn)
    tok = current_execution.set(Execution(job.id, "w-1", job.execution_token, MagicMock()))
    try:
        with (
            patch(
                "app.services.calculation_policy.candidate_analyze_opt_enabled",
                return_value=True,
            ),
            patch("app.services.data_publication.checkpoint"),
        ):
            with pytest.raises(OperationalError):
                ws._maybe_analyze_trade_status_candidates(
                    table_name="stock_trade_status_daily",
                    source_id=job.id,
                    batch_rows=10_000,
                    has_remaining_batches=True,
                )
    finally:
        current_execution.reset(tok)


def test_restore_failure_after_analyze_is_never_swallowed():
    restore_err = _make_pg_error("08006", "connection failure during restore")
    conn = _FakeConn(restore_error=restore_err)
    ws, job, _ = _make_workspace(conn=conn)
    tok = current_execution.set(Execution(job.id, "w-1", job.execution_token, MagicMock()))
    try:
        with (
            patch(
                "app.services.calculation_policy.candidate_analyze_opt_enabled",
                return_value=True,
            ),
            patch("app.services.data_publication.checkpoint"),
        ):
            with pytest.raises(OperationalError):
                ws._maybe_analyze_trade_status_candidates(
                    table_name="stock_trade_status_daily",
                    source_id=job.id,
                    batch_rows=10_000,
                    has_remaining_batches=True,
                )
    finally:
        current_execution.reset(tok)


@pytest.mark.parametrize("post_err", [JobCancelled("cancelled"), JobOwnershipLost("lost")])
def test_cancel_or_ownership_loss_after_whitelisted_timeout_propagates(post_err):
    err = _make_pg_error("55P03", "canceling statement due to lock timeout")
    conn = _FakeConn(analyze_error=err)
    ws, job, _ = _make_workspace(conn=conn)
    tok = current_execution.set(Execution(job.id, "w-1", job.execution_token, MagicMock()))
    try:
        with (
            patch(
                "app.services.calculation_policy.candidate_analyze_opt_enabled",
                return_value=True,
            ),
            patch("app.services.data_publication.checkpoint", side_effect=[None, post_err]),
        ):
            with pytest.raises(type(post_err)):
                ws._maybe_analyze_trade_status_candidates(
                    table_name="stock_trade_status_daily",
                    source_id=job.id,
                    batch_rows=10_000,
                    has_remaining_batches=True,
                )
    finally:
        current_execution.reset(tok)


# ---------------------------------------------------------------------------
# 5. Cross-job / reused-session state isolation
# ---------------------------------------------------------------------------


def test_cross_job_workspaces_do_not_share_threshold_or_attempt_state():
    conn1 = _FakeConn()
    conn2 = _FakeConn()
    ws1, job1, _ = _make_workspace(conn=conn1)
    ws2, job2, _ = _make_workspace(conn=conn2)

    tok1 = current_execution.set(Execution(job1.id, "w-1", job1.execution_token, MagicMock()))
    try:
        with (
            patch(
                "app.services.calculation_policy.candidate_analyze_opt_enabled",
                return_value=True,
            ),
            patch("app.services.data_publication.checkpoint"),
        ):
            ws1._maybe_analyze_trade_status_candidates(
                table_name="stock_trade_status_daily",
                source_id=job1.id,
                batch_rows=10_000,
                has_remaining_batches=True,
            )
    finally:
        current_execution.reset(tok1)
    assert len(conn1.statements) > 0

    tok2 = current_execution.set(Execution(job2.id, "w-1", job2.execution_token, MagicMock()))
    try:
        with (
            patch(
                "app.services.calculation_policy.candidate_analyze_opt_enabled",
                return_value=True,
            ),
            patch("app.services.data_publication.checkpoint"),
        ):
            # Job 2 starts fresh at 0 -> 5,000 rows must NOT trigger yet
            ws2._maybe_analyze_trade_status_candidates(
                table_name="stock_trade_status_daily",
                source_id=job2.id,
                batch_rows=5_000,
                has_remaining_batches=True,
            )
            assert conn2.statements == []
            # Reaches 10,000 -> triggers independently for job 2
            ws2._maybe_analyze_trade_status_candidates(
                table_name="stock_trade_status_daily",
                source_id=job2.id,
                batch_rows=5_000,
                has_remaining_batches=True,
            )
            assert len(conn2.statements) > 0
    finally:
        current_execution.reset(tok2)


# ---------------------------------------------------------------------------
# 6. R1: Diagnostics outcome differentiation (from real upsert) & active_policy guard
# ---------------------------------------------------------------------------


def test_r1_missing_active_policy_never_enables_candidate_analyze():
    assert cp.active_policy.get() is None
    s_on = _fake_settings(publication_candidate_analyze_enabled=True)
    assert cp.candidate_analyze_opt_enabled(s_on) is False


@pytest.mark.parametrize(
    ("analyze_err", "expected_outcome", "expected_sqlstate", "expect_raise"),
    [
        (None, "ok", None, False),
        (
            _make_pg_error("55P03", "canceling statement due to lock timeout"),
            "skipped_lock_timeout",
            "55P03",
            False,
        ),
        (
            _make_pg_error("57014", "canceling statement due to statement timeout"),
            "skipped_statement_timeout",
            "57014",
            False,
        ),
        (
            _make_pg_error("57014", "canceling statement due to user request"),
            "error",
            "57014",
            True,
        ),
    ],
)
def test_r1_real_upsert_diagnostics_distinguish_all_outcomes(
    analyze_err, expected_outcome, expected_sqlstate, expect_raise
):
    from datetime import date

    from app.services.execution_diagnostics import ExecutionDiagnostics, active_diagnostics

    conn = _FakeConn(lock_timeout="5s", statement_timeout="5min", analyze_error=analyze_err)
    ws, job, _ = _make_workspace(conn=conn)
    ws.register_source = MagicMock()
    ws._lookup_batch = MagicMock(return_value=({}, {}, None))
    ws._store = MagicMock()

    # 10,500 rows = 21 batches (threshold 10,000 reached at batch 20 with batch 21 remaining)
    d0 = date(2025, 1, 2)
    payload = [
        {"trade_date": d0, "ts_code": f"{i:06d}.SZ", "calc_run_id": job.id}
        for i in range(10_500)
    ]

    diag = ExecutionDiagnostics()
    diag_tok = active_diagnostics.set(diag)
    exec_tok = current_execution.set(Execution(job.id, "w-1", job.execution_token, MagicMock()))
    try:
        with (
            patch(
                "app.services.calculation_policy.candidate_analyze_opt_enabled",
                return_value=True,
            ),
            patch("app.services.data_publication.checkpoint"),
        ):
            if expect_raise:
                with pytest.raises(OperationalError):
                    ws.upsert(StockTradeStatusDaily, payload, ["trade_date", "ts_code"])
            else:
                written = ws.upsert(StockTradeStatusDaily, payload, ["trade_date", "ts_code"])
                assert written == 10_500
    finally:
        current_execution.reset(exec_tok)
        active_diagnostics.reset(diag_tok)

    snap = diag.snapshot()
    events = snap["candidate_analyze_events"]
    assert len(events) == 1
    ev = events[0]
    assert ev["attempt"] == 1
    assert ev["table_name"] == "stock_trade_status_daily"
    assert ev["rows"] == 10_000
    assert ev["outcome"] == expected_outcome
    assert ev["sqlstate"] == expected_sqlstate
    summary = snap["candidate_analyze_summary"]
    assert summary["attempts"] == 1
    assert summary["ok"] == (1 if expected_outcome == "ok" else 0)
    assert summary["skipped_lock_timeout"] == (
        1 if expected_outcome == "skipped_lock_timeout" else 0
    )
    assert summary["skipped_statement_timeout"] == (
        1 if expected_outcome == "skipped_statement_timeout" else 0
    )
    assert summary["errors"] == (1 if expected_outcome == "error" else 0)


def test_r1_post_analyze_checkpoint_error_preserves_attempt_fact_and_propagates():
    from app.services.execution_diagnostics import ExecutionDiagnostics, active_diagnostics

    conn = _FakeConn(lock_timeout="5s", statement_timeout="5min")
    ws, job, _ = _make_workspace(conn=conn)
    diag = ExecutionDiagnostics()
    diag_tok = active_diagnostics.set(diag)
    exec_tok = current_execution.set(Execution(job.id, "w-1", job.execution_token, MagicMock()))
    try:
        with (
            patch(
                "app.services.calculation_policy.candidate_analyze_opt_enabled",
                return_value=True,
            ),
            patch(
                "app.services.data_publication.checkpoint",
                side_effect=[None, JobCancelled("cancelled_after_analyze")],
            ),
        ):
            with pytest.raises(JobCancelled):
                ws._maybe_analyze_trade_status_candidates(
                    table_name="stock_trade_status_daily",
                    source_id=job.id,
                    batch_rows=10_000,
                    has_remaining_batches=True,
                )
    finally:
        current_execution.reset(exec_tok)
        active_diagnostics.reset(diag_tok)

    snap = diag.snapshot()
    assert len(snap["candidate_analyze_events"]) == 1
    assert snap["candidate_analyze_events"][0]["outcome"] == "ok"


def test_r2_non_target_table_skips_without_requiring_ready_while_target_enforces_ready():
    minimal_ws = dp.PublicationWorkspace.__new__(dp.PublicationWorkspace)
    # Non-target table must exit before inspecting self.ready.
    res = minimal_ws._maybe_analyze_trade_status_candidates(
        table_name="stock_factor_daily",
        source_id=uuid.uuid4(),
        batch_rows=10_000,
        has_remaining_batches=True,
    )
    assert res is None

    # Target table strictly requires self.ready is True.
    conn = _FakeConn(lock_timeout="5s", statement_timeout="5min")
    ws_not_ready, job, _ = _make_workspace(conn=conn, ready=False)
    exec_tok = current_execution.set(Execution(job.id, "w-1", job.execution_token, MagicMock()))
    try:
        with patch(
            "app.services.calculation_policy.candidate_analyze_opt_enabled",
            return_value=True,
        ):
            res_target = ws_not_ready._maybe_analyze_trade_status_candidates(
                table_name="stock_trade_status_daily",
                source_id=job.id,
                batch_rows=10_000,
                has_remaining_batches=True,
            )
    finally:
        current_execution.reset(exec_tok)
    assert res_target is None
    assert conn.statements == []


def test_removed_publish_date_prefilter_true_record_is_rejected_not_silently_off():
    """After removing the PUBLISH-05 date-prefilter switch, any old frozen record across
    V1-V5 may only omit publication_date_prefilter_enabled or carry strict literal bool False;
    True, int 1/0, str 'true'/'false', None, etc. must all be rejected with PolicyChanged.
    """
    from app.core.config import Settings
    from app.services import calculation_policy as cp

    settings = Settings(_env_file=None)
    src = cp.runtime_source()
    job_hist = SimpleNamespace(id=uuid.uuid4(), job_metadata={}, target_trade_date=None)
    base_rec = cp.ExecutionPolicy.freeze(job_hist, settings, source=src).record
    assert "publication_date_prefilter_enabled" not in base_rec

    for v in range(1, 6):
        ver_base = dict(base_rec)
        ver_base["schema_version"] = getattr(cp, f"EXECUTION_SCHEMA_V{v}")
        for min_ver, field in (
            (5, "publication_candidate_analyze_enabled"),
            (4, "recalculation_latency_optimization_enabled"),
            (3, "publication_candidate_lookup_optimization_enabled"),
            (2, "source_verify_optimization_enabled"),
        ):
            if v < min_ver:
                ver_base.pop(field, None)

        # Absent -> accepted
        job_absent = SimpleNamespace(
            id=job_hist.id,
            job_metadata={"calculation_execution": dict(ver_base)},
            target_trade_date=None,
        )
        pol_ok = cp.ExecutionPolicy.freeze(job_absent, settings, source=src)
        assert pol_ok.record["job_id"] == str(job_hist.id)

        # Strict literal bool False -> accepted
        job_false = SimpleNamespace(
            id=job_hist.id,
            job_metadata={
                "calculation_execution": {**ver_base, "publication_date_prefilter_enabled": False}
            },
            target_trade_date=None,
        )
        pol_false = cp.ExecutionPolicy.freeze(job_false, settings, source=src)
        assert pol_false.record["job_id"] == str(job_hist.id)

        # Non-False / non-bool values -> REJECTED with PolicyChanged
        for bad_val in (True, 1, 0, "true", "false", None, [], {}):
            bad_rec = {**ver_base, "publication_date_prefilter_enabled": bad_val}
            job_bad = SimpleNamespace(
                id=job_hist.id,
                job_metadata={"calculation_execution": bad_rec},
                target_trade_date=None,
            )
            with pytest.raises(cp.PolicyChanged):
                cp.ExecutionPolicy.freeze(job_bad, settings, source=src)



