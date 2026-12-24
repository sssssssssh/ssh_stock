"""RED/GREEN unit tests for CANCEL-LOCK-01 / CANCEL-LOCK-R1: bounded cancel response
without modifying publication's FOR NO KEY UPDATE owner lock or normal enqueue/claim.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from app.api.v1 import jobs as jobs_api
from app.models.job import JobRun
from fastapi import HTTPException
from sqlalchemy.exc import OperationalError


def _pg_err(sqlstate: str, msg: str = "lock not available"):
    orig = Exception(msg)
    orig.sqlstate = sqlstate
    return OperationalError("SELECT ... FOR NO KEY UPDATE", {}, orig)


def _fake_budget(max_ms: int = 250):
    return SimpleNamespace(
        max_budget_ms=max_ms,
        deadline=1e18,
        stmt_timeout_ms=300000,
        is_postgres=True,
    )


def _make_job(
    *,
    job_id: uuid.UUID | None = None,
    status: str = "RUNNING",
    job_type: str = "recalculate",
    cancel_requested: bool = False,
    parent_job_id: uuid.UUID | None = None,
    execution_token: uuid.UUID | None = None,
    metadata: dict | None = None,
):
    now = datetime.now(UTC)
    return JobRun(
        id=job_id or uuid.uuid4(),
        job_type=job_type,
        status=status,
        started_at=now,
        heartbeat_at=now,
        execution_token=execution_token or uuid.uuid4(),
        cancel_requested=cancel_requested,
        parent_job_id=parent_job_id,
        job_metadata=metadata or {},
    )


def test_cancel_advisory_lock_55p03_returns_409_busy_and_rolls_back():
    job = _make_job(status="RUNNING")
    fresh = _make_job(job_id=job.id, status="RUNNING", cancel_requested=False)
    db = MagicMock()
    db.get.side_effect = [job, fresh]
    db.get_bind.return_value = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    with (
        patch.object(jobs_api, "_init_cancel_lock_budget", return_value=_fake_budget()),
        patch.object(
            jobs_api, "_acquire_cancel_advisory_lock", side_effect=_pg_err("55P03")
        ),
    ):
        with pytest.raises(HTTPException) as exc_info:
            jobs_api.cancel_job(job.id, db)
    assert exc_info.value.status_code == 409
    assert exc_info.value.detail["code"] == "JOB_CANCEL_LOCK_BUSY"
    assert exc_info.value.detail["cancel_registered"] is False
    db.rollback.assert_called()


def test_cancel_advisory_lock_55p03_rereads_concurrent_registration():
    """Advisory lock 55P03 must re-read fresh snapshot; if another request concurrently
    registered cancel_requested=True, return 200 idempotently (not unregistered).
    """
    job = _make_job(status="RUNNING", cancel_requested=False)
    fresh = _make_job(job_id=job.id, status="RUNNING", cancel_requested=True)
    db = MagicMock()
    db.get.side_effect = [job, fresh]
    db.get_bind.return_value = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    with (
        patch.object(jobs_api, "_init_cancel_lock_budget", return_value=_fake_budget()),
        patch.object(
            jobs_api, "_acquire_cancel_advisory_lock", side_effect=_pg_err("55P03")
        ),
    ):
        res = jobs_api.cancel_job(job.id, db)
    assert res["meta"] == {"cancel_accepted": True, "cancel_completed": False}
    assert res["data"]["cancel_requested"] is True
    db.rollback.assert_called()


def test_cancel_preserves_stricter_session_50ms_lock_timeout_before_advisory_lock():
    """Existing 50ms session lock_timeout must NOT be widened before advisory lock."""
    db = MagicMock()
    db.get_bind.return_value = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    r_lock = MagicMock()
    r_lock.scalar.return_value = "50ms"
    r_stmt = MagicMock()
    r_stmt.scalar.return_value = "30000ms"
    db.execute.side_effect = [r_lock, r_stmt, MagicMock(), MagicMock(), MagicMock()]
    budget = jobs_api._init_cancel_lock_budget(db)
    assert budget.max_budget_ms == 50
    assert budget.stmt_timeout_ms == 30000
    jobs_api._acquire_cancel_advisory_lock(db, budget)
    lock_sets = [
        call.args[1]["timeout_ms"]
        for call in db.execute.call_args_list
        if len(call.args) > 1 and isinstance(call.args[1], dict) and "timeout_ms" in call.args[1]
    ]
    assert lock_sets
    for val in lock_sets:
        assert int(val.rstrip("ms")) <= 50


def test_cancel_row_lock_55p03_running_rolls_back_and_returns_409_busy():
    job = _make_job(status="RUNNING", cancel_requested=False)
    fresh = _make_job(job_id=job.id, status="RUNNING", cancel_requested=False)
    db = MagicMock()
    db.get.side_effect = [job, fresh]
    db.get_bind.return_value = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    db.scalar.side_effect = [_pg_err("55P03")]
    with (
        patch.object(jobs_api, "_init_cancel_lock_budget", return_value=_fake_budget()),
        patch.object(jobs_api, "_acquire_cancel_advisory_lock"),
        patch.object(jobs_api, "_apply_remaining_cancel_lock_timeout"),
    ):
        with pytest.raises(HTTPException) as exc_info:
            jobs_api.cancel_job(job.id, db)
    assert exc_info.value.status_code == 409
    assert exc_info.value.detail["code"] == "JOB_CANCEL_BUSY"
    assert exc_info.value.detail["cancel_registered"] is False
    assert "任务正忙，取消请求尚未登记" in exc_info.value.detail["message"]
    db.rollback.assert_called()


@pytest.mark.parametrize(
    "fresh_status,expected_code",
    [
        ("SUCCESS", "JOB_ALREADY_TERMINAL"),
        ("FAILED", "JOB_ALREADY_TERMINAL"),
    ],
)
def test_cancel_row_lock_55p03_fresh_terminal_returns_already_terminal(
    fresh_status, expected_code
):
    job = _make_job(status="RUNNING")
    fresh = _make_job(job_id=job.id, status=fresh_status)
    db = MagicMock()
    db.get.side_effect = [job, fresh]
    db.get_bind.return_value = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    db.scalar.side_effect = [_pg_err("55P03")]
    with (
        patch.object(jobs_api, "_init_cancel_lock_budget", return_value=_fake_budget()),
        patch.object(jobs_api, "_acquire_cancel_advisory_lock"),
        patch.object(jobs_api, "_apply_remaining_cancel_lock_timeout"),
    ):
        with pytest.raises(HTTPException) as exc_info:
            jobs_api.cancel_job(job.id, db)
    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == {"code": expected_code}
    db.rollback.assert_called()


def test_cancel_row_lock_55p03_fresh_unconfirmed_returns_execution_unconfirmed():
    job = _make_job(status="RUNNING")
    fresh = _make_job(
        job_id=job.id, status="RUNNING", metadata={"execution_unconfirmed": True}
    )
    db = MagicMock()
    db.get.side_effect = [job, fresh]
    db.get_bind.return_value = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    db.scalar.side_effect = [_pg_err("55P03")]
    with (
        patch.object(jobs_api, "_init_cancel_lock_budget", return_value=_fake_budget()),
        patch.object(jobs_api, "_acquire_cancel_advisory_lock"),
        patch.object(jobs_api, "_apply_remaining_cancel_lock_timeout"),
    ):
        with pytest.raises(HTTPException) as exc_info:
            jobs_api.cancel_job(job.id, db)
    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == {"code": "JOB_EXECUTION_UNCONFIRMED"}
    db.rollback.assert_called()


def test_cancel_row_lock_55p03_checks_parent_execution_unconfirmed():
    parent = _make_job(status="RUNNING", metadata={"execution_unconfirmed": True})
    child = _make_job(status="RUNNING", parent_job_id=parent.id)
    fresh_child = _make_job(job_id=child.id, status="RUNNING", parent_job_id=parent.id)
    db = MagicMock()
    db.get.side_effect = [child, fresh_child, parent]
    db.get_bind.return_value = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    db.scalar.side_effect = [_pg_err("55P03")]
    with (
        patch.object(jobs_api, "_init_cancel_lock_budget", return_value=_fake_budget()),
        patch.object(jobs_api, "_acquire_cancel_advisory_lock"),
        patch.object(jobs_api, "_apply_remaining_cancel_lock_timeout"),
    ):
        with pytest.raises(HTTPException) as exc_info:
            jobs_api.cancel_job(child.id, db)
    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == {"code": "JOB_EXECUTION_UNCONFIRMED"}
    db.rollback.assert_called()


def test_cancel_row_lock_55p03_fresh_already_cancelled_is_idempotent():
    job = _make_job(status="RUNNING")
    fresh = _make_job(job_id=job.id, status="CANCELLED", cancel_requested=True)
    db = MagicMock()
    db.get.side_effect = [job, fresh]
    db.get_bind.return_value = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    db.scalar.side_effect = [_pg_err("55P03")]
    with (
        patch.object(jobs_api, "_init_cancel_lock_budget", return_value=_fake_budget()),
        patch.object(jobs_api, "_acquire_cancel_advisory_lock"),
        patch.object(jobs_api, "_apply_remaining_cancel_lock_timeout"),
    ):
        res = jobs_api.cancel_job(job.id, db)
    assert res["meta"] == {"cancel_accepted": True, "cancel_completed": True}
    db.rollback.assert_called()


def test_cancel_row_lock_55p03_fresh_already_cancel_requested_is_idempotent():
    job = _make_job(status="RUNNING")
    fresh = _make_job(job_id=job.id, status="RUNNING", cancel_requested=True)
    db = MagicMock()
    db.get.side_effect = [job, fresh]
    db.get_bind.return_value = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    db.scalar.side_effect = [_pg_err("55P03")]
    with (
        patch.object(jobs_api, "_init_cancel_lock_budget", return_value=_fake_budget()),
        patch.object(jobs_api, "_acquire_cancel_advisory_lock"),
        patch.object(jobs_api, "_apply_remaining_cancel_lock_timeout"),
    ):
        res = jobs_api.cancel_job(job.id, db)
    assert res["meta"] == {"cancel_accepted": True, "cancel_completed": False}
    db.rollback.assert_called()


def test_cancel_non_55p03_db_error_propagates_unchanged():
    job = _make_job(status="RUNNING")
    db = MagicMock()
    db.get.return_value = job
    db.get_bind.return_value = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    err = _pg_err("08006", "connection failure")
    db.scalar.side_effect = [err]
    with (
        patch.object(jobs_api, "_init_cancel_lock_budget", return_value=_fake_budget()),
        patch.object(jobs_api, "_acquire_cancel_advisory_lock"),
        patch.object(jobs_api, "_apply_remaining_cancel_lock_timeout"),
    ):
        with pytest.raises(OperationalError) as caught:
            jobs_api.cancel_job(job.id, db)
    assert caught.value is err


def test_cancel_reread_db_error_propagates_without_claiming_status():
    """If post-rollback fresh snapshot read fails, propagate DB error cleanly."""
    job = _make_job(status="RUNNING")
    err = _pg_err("08006", "connection lost during reread")
    db = MagicMock()
    db.get.side_effect = [job, err]
    db.get_bind.return_value = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    db.scalar.side_effect = [_pg_err("55P03")]
    with (
        patch.object(jobs_api, "_init_cancel_lock_budget", return_value=_fake_budget()),
        patch.object(jobs_api, "_acquire_cancel_advisory_lock"),
        patch.object(jobs_api, "_apply_remaining_cancel_lock_timeout"),
    ):
        with pytest.raises(OperationalError) as caught:
            jobs_api.cancel_job(job.id, db)
    assert caught.value is err


@pytest.mark.parametrize(
    "current_setting,expected_ms",
    [
        ("0", 250),
        ("5s", 250),
        ("5000ms", 250),
        ("100ms", 100),
        ("250ms", 250),
    ],
)
def test_cap_cancel_row_lock_timeout_never_widens(current_setting, expected_ms):
    db = MagicMock()
    db.get_bind.return_value = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    read_res = MagicMock()
    read_res.scalar.return_value = current_setting
    db.execute.side_effect = [read_res, MagicMock()]
    applied = jobs_api._cap_cancel_row_lock_timeout(db)
    assert applied == expected_ms
    set_call = db.execute.call_args_list[1]
    assert set_call.args[1] == {"timeout_ms": f"{expected_ms}ms"}


def test_cancel_parent_child_rollback_on_child_55p03():
    parent = _make_job(status="RUNNING", cancel_requested=False)
    child = _make_job(status="RUNNING", parent_job_id=parent.id, cancel_requested=False)
    fresh_child = _make_job(
        job_id=child.id, status="RUNNING", parent_job_id=parent.id, cancel_requested=False
    )
    db = MagicMock()
    db.get.side_effect = [child, fresh_child, parent]
    db.get_bind.return_value = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    db.scalar.side_effect = [parent, _pg_err("55P03")]
    with (
        patch.object(jobs_api, "_init_cancel_lock_budget", return_value=_fake_budget()),
        patch.object(jobs_api, "_acquire_cancel_advisory_lock"),
        patch.object(jobs_api, "_apply_remaining_cancel_lock_timeout"),
    ):
        with pytest.raises(HTTPException) as exc_info:
            jobs_api.cancel_job(child.id, db)
    assert exc_info.value.status_code == 409
    assert exc_info.value.detail["code"] == "JOB_CANCEL_BUSY"
    assert exc_info.value.detail["cancel_registered"] is False
    db.rollback.assert_called_once()
    db.commit.assert_not_called()


def test_cancel_http_route_returns_409_busy_payload():
    from app.core.db import get_db
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    job = _make_job(status="RUNNING")
    fresh = _make_job(job_id=job.id, status="RUNNING")
    db = MagicMock()
    db.get.side_effect = [job, fresh]
    db.get_bind.return_value = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    db.scalar.side_effect = [_pg_err("55P03")]

    test_app = FastAPI()
    test_app.include_router(jobs_api.router, prefix="/api/v1/jobs")
    test_app.dependency_overrides[get_db] = lambda: db
    client = TestClient(test_app)
    with (
        patch.object(jobs_api, "_init_cancel_lock_budget", return_value=_fake_budget()),
        patch.object(jobs_api, "_acquire_cancel_advisory_lock"),
        patch.object(jobs_api, "_apply_remaining_cancel_lock_timeout"),
    ):
        resp = client.post(f"/api/v1/jobs/{job.id}/cancel")
    assert resp.status_code == 409
    body = resp.json()
    assert body["detail"]["code"] == "JOB_CANCEL_BUSY"
    assert body["detail"]["cancel_registered"] is False
    assert "任务正忙，取消请求尚未登记" in body["detail"]["message"]
