import inspect
import time
from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace
from uuid import uuid4

import app.api.v1.jobs as jobs_api
import app.core.db as db_module
import app.services.calculation_policy as policy_module
import app.services.job_guard as guard_module
import app.services.job_worker as worker_module
import app.services.service_heartbeat as heartbeat_module
import pytest
from app.repositories.job_run import touch_job_heartbeat, update_job
from app.services.dirty import recover_stale_processing_ranges, reopen_dirty_ranges_after_cancel
from app.services.job_worker import claim_next_job, execute_claimed_job
from fastapi import HTTPException
from sqlalchemy.dialects import postgresql
from sqlalchemy.exc import OperationalError, PendingRollbackError


@pytest.fixture(autouse=True)
def cancellation_unit_lock_boundary(monkeypatch):
    # Real locking/cancellation races are covered by the independent PG17 suite.
    monkeypatch.setattr(jobs_api, "_acquire_ingestion_advisory_lock", lambda db: None)


def _worker_reconnect_scenario(monkeypatch, *, error=None, poll_seconds=2):
    state = SimpleNamespace(calls=[], sleeps=[], settings=[], starts=[], joins=[], sources=[])
    state.previous_source = policy_module.worker_source.get()
    state.source = dict(source_sha256="a" * 64, commit_sha="0" * 40, worktree="CLEAN")
    if error is None:
        error = OperationalError("synthetic", {}, RuntimeError("database unavailable"))

    def source():
        assert policy_module.worker_source.get() is state.previous_source
        state.sources.append("source")
        return state.source

    def heartbeat(name):
        state.starts.append(name)
        return (SimpleNamespace(set=lambda: state.calls.append("stopped")),
                SimpleNamespace(join=lambda timeout: state.joins.append(timeout)))

    def loop():
        assert policy_module.worker_source.get() is state.source
        state.calls.append("loop")
        if state.calls.count("loop") == 1:
            raise error
        raise KeyboardInterrupt

    def setting(key, default):
        state.settings.append((key, default))
        assert (key, default) == ("worker_poll_seconds", 2)
        return poll_seconds

    def sleep(seconds):
        state.sleeps.append(seconds)
        state.calls.append("backoff")

    def forbidden(*args, **kwargs):
        raise AssertionError("UNIT_EXTERNAL_DEPENDENCY_FORBIDDEN")

    monkeypatch.setattr(policy_module, "runtime_source", source)
    monkeypatch.setattr(worker_module, "start_service_heartbeat", heartbeat)
    monkeypatch.setattr(worker_module, "_run_worker_loop", loop, raising=False)
    monkeypatch.setattr(worker_module, "scheduler_setting", setting)
    # Replace only this module's reference, never the shared stdlib time.sleep.
    monkeypatch.setattr(worker_module, "time", SimpleNamespace(sleep=sleep))
    for module in (worker_module, db_module, heartbeat_module):
        monkeypatch.setattr(module, "SessionLocal", forbidden)
    monkeypatch.setattr(guard_module, "get_settings", forbidden)
    return state


def test_worker_reconnects_after_database_error_without_replaying_job(monkeypatch):
    state = _worker_reconnect_scenario(monkeypatch)
    with pytest.raises(KeyboardInterrupt):
        worker_module.run_worker()
    calls = state.calls
    assert calls == ["loop", "backoff", "loop", "stopped"]
    assert state.sleeps == [2.0]
    assert state.settings == [("worker_poll_seconds", 2)]
    assert state.starts == ["worker"] and state.joins == [5]
    assert state.sources == ["source"]
    assert policy_module.worker_source.get() is state.previous_source


def test_reconnect_isolated_from_other_module_sleep_and_cached_settings(monkeypatch):
    original_sleep = time.sleep
    # A logger/other module may wait during error handling. It is not a backoff.
    monkeypatch.setattr(worker_module.logger, "error", lambda *a, **k: time.sleep(0))
    test_worker_reconnects_after_database_error_without_replaying_job(monkeypatch)
    assert time.sleep is original_sleep


@pytest.mark.parametrize("error", [
    OperationalError("synthetic", {}, RuntimeError("database unavailable")),
    PendingRollbackError("synthetic"),
])
@pytest.mark.parametrize("poll_seconds, expected", [(0, 1.0), (-3, 1.0), (7.25, 7.25)])
def test_reconnect_exception_types_and_minimum_backoff(monkeypatch, error, poll_seconds, expected):
    state = _worker_reconnect_scenario(monkeypatch, error=error, poll_seconds=poll_seconds)
    with pytest.raises(KeyboardInterrupt):
        worker_module.run_worker()
    assert state.calls == ["loop", "backoff", "loop", "stopped"]
    assert state.sleeps == [expected]
    assert state.settings == [("worker_poll_seconds", 2)]
    assert state.starts == ["worker"] and state.joins == [5]
    assert policy_module.worker_source.get() is state.previous_source


def test_worker_non_database_error_propagates_without_reconnect(monkeypatch):
    error = ValueError("synthetic")
    state = _worker_reconnect_scenario(monkeypatch, error=error)
    with pytest.raises(ValueError) as caught:
        worker_module.run_worker()
    assert caught.value is error
    assert state.calls == ["loop", "stopped"]
    assert state.sleeps == [] and state.settings == []
    assert state.starts == ["worker"] and state.joins == [5]
    assert policy_module.worker_source.get() is state.previous_source


@pytest.mark.parametrize("interrupt", [False, True])
def test_worker_source_context_and_test_dependencies_restore(monkeypatch, interrupt):
    dependencies = [(worker_module, name) for name in (
        "time", "SessionLocal", "scheduler_setting", "_run_worker_loop", "start_service_heartbeat",
    )] + [(policy_module, "runtime_source"), (guard_module, "get_settings"),
         (db_module, "SessionLocal"), (heartbeat_module, "SessionLocal")]
    before = [getattr(module, name) for module, name in dependencies]
    prior = dict(source_sha256="b" * 64, commit_sha=None, worktree="UNAVAILABLE")
    token = policy_module.worker_source.set(prior)
    try:
        with monkeypatch.context() as local:
            if interrupt:
                test_worker_reconnects_after_database_error_without_replaying_job(local)
            else:
                state = _worker_reconnect_scenario(local)

                def normal_return():
                    assert policy_module.worker_source.get() is state.source

                local.setattr(worker_module, "_run_worker_with_source", normal_return)
                worker_module.run_worker()
            assert policy_module.worker_source.get() is prior
        assert all(getattr(module, name) is original
                   for (module, name), original in zip(dependencies, before, strict=True))
        assert time.sleep is worker_module.time.sleep
    finally:
        policy_module.worker_source.reset(token)


@pytest.fixture
def heartbeat_dispatch(monkeypatch):
    """Real current dispatcher/repository, fake sessions and never-started OS threads."""
    from contextlib import nullcontext

    import app.core.config as config
    import app.services.data_publication as publication

    state = SimpleNamespace(start_failures=0, join_error=None, threads=[], calls=[],
                            jobs={}, sessions=[], cas_rows=1, publications=[])

    class Db:
        def __init__(self):
            self.info = {}
            self.no_autoflush = nullcontext()
            state.sessions.append(self)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def get(self, model, key):
            return state.jobs[key]

        def get_bind(self):
            return SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))

        def commit(self):
            state.calls.append("commit")

        def rollback(self):
            state.calls.append("rollback")

        def refresh(self, job):
            pass

        def execute(self, statement):
            # Compile the real repository CAS; no SQL is sent to any engine.
            compiled = statement.compile(dialect=postgresql.dialect())
            sql = str(compiled)
            assert "job_run.worker_id =" in sql and "job_run.execution_token =" in sql
            assert "job_run.status =" in sql
            state.calls.append("cas")
            if state.cas_rows == 1:
                execution = worker_module.current_execution.get()
                job = state.jobs[execution.job_id]
                for key in ("status", "error_message", "step"):
                    if key in compiled.params:
                        setattr(job, key, compiled.params[key])
            return SimpleNamespace(rowcount=state.cas_rows)

    class Thread:
        def __init__(self, **kwargs):
            self.started = False
            self.joins = []
            self.stop = kwargs["args"][2]
            state.threads.append(self)

        def start(self):
            if state.start_failures:
                state.start_failures -= 1
                raise RuntimeError("SYNTHETIC_THREAD_START_FAILURE")
            self.started = True

        def join(self, timeout):
            self.joins.append(timeout)
            if not self.started:
                raise RuntimeError("cannot join thread before it is started")
            if state.join_error:
                raise state.join_error

    def job():
        value = SimpleNamespace(id=uuid4(), job_type="validate_data", status="RUNNING",
                                job_metadata={}, worker_id="offline-worker",
                                execution_token=uuid4(),
                                step=None, target_trade_date=None)
        state.jobs[value.id] = value
        return value

    def dispatch(db, value):
        return execute_claimed_job(db, value.id, expected_worker=value.worker_id,
                                   expected_token=value.execution_token)

    def finish(db, value, status):
        state.publications.append(status)
        assert "publication_workspace" not in db.info
        return None

    # Only external effects are substituted. The dispatcher and update_job are real.
    monkeypatch.setattr(worker_module.threading, "Thread", Thread)
    monkeypatch.setattr(worker_module, "checkpoint", lambda: None)
    monkeypatch.setattr(worker_module, "run_validate_data_job",
                        lambda db, value, metadata: state.calls.append(("business", value.id)))
    monkeypatch.setattr(publication, "finish_publication", finish)
    monkeypatch.setattr(config, "get_settings", lambda: SimpleNamespace(
        perf_diagnostics_enabled=False))
    monkeypatch.setattr(worker_module, "get_settings", lambda: SimpleNamespace(
        perf_diagnostics_enabled=False))
    monkeypatch.setattr(worker_module.logger, "exception", lambda *a, **k: None)
    state.Db, state.job, state.dispatch = Db, job, dispatch
    return state


def _assert_heartbeat_context_clean(db, execution, progress):
    assert worker_module.current_execution.get() is execution
    assert worker_module.current_progress.get() is progress
    assert "data_task_timeouts" not in db.info
    assert "data_execution_job_id" not in db.info


def test_heartbeat_start_failure_records_failed_without_join_or_replay(heartbeat_dispatch):
    state = heartbeat_dispatch
    state.start_failures = 1
    job, db = state.job(), state.Db()
    execution = worker_module.current_execution.get()
    progress = worker_module.current_progress.get()
    state.dispatch(db, job)
    assert job.status == "FAILED"
    assert job.error_message == "SYNTHETIC_THREAD_START_FAILURE"
    assert state.calls.count("rollback") == 1 and state.calls.count("cas") == 1
    assert state.threads[0].joins == [] and state.threads[0].stop.is_set()
    assert state.publications == ["FAILED"]
    assert not any(isinstance(call, tuple) for call in state.calls)
    _assert_heartbeat_context_clean(db, execution, progress)
    state.dispatch(db, job)
    assert len(state.threads) == 1 and state.calls.count("cas") == 1


@pytest.mark.parametrize("join_fails", [False, True])
def test_started_heartbeat_keeps_join_timeout_and_error(heartbeat_dispatch, join_fails):
    state = heartbeat_dispatch
    job, db = state.job(), state.Db()
    execution = worker_module.current_execution.get()
    progress = worker_module.current_progress.get()
    error = RuntimeError("SYNTHETIC_JOIN_FAILURE")
    if join_fails:
        state.join_error = error
        with pytest.raises(RuntimeError) as caught:
            state.dispatch(db, job)
        assert caught.value is error
    else:
        state.dispatch(db, job)
    assert state.threads[0].joins == [5] and state.threads[0].stop.is_set()
    assert ("business", job.id) in state.calls
    assert state.publications == [] and job.status == "RUNNING"
    _assert_heartbeat_context_clean(db, execution, progress)


@pytest.mark.parametrize("error", [worker_module.JobCancelled, worker_module.JobOwnershipLost])
def test_heartbeat_cleanup_preserves_cancel_and_ownership(heartbeat_dispatch, monkeypatch, error):
    state = heartbeat_dispatch
    job, db = state.job(), state.Db()
    execution = worker_module.current_execution.get()
    progress = worker_module.current_progress.get()

    def stop():
        raise error("SYNTHETIC_STOP")

    monkeypatch.setattr(worker_module, "checkpoint", stop)
    monkeypatch.setattr(worker_module, "_finish_data_cancellation",
                        lambda db, value: state.calls.append("cancelled"))
    state.dispatch(db, job)
    assert state.calls.count("rollback") == 1
    assert ("cancelled" in state.calls) is (error is worker_module.JobCancelled)
    assert state.threads[0].joins == [5] and state.threads[0].stop.is_set()
    assert state.publications == [] and "cas" not in state.calls
    assert not any(isinstance(call, tuple) for call in state.calls)
    _assert_heartbeat_context_clean(db, execution, progress)


def test_heartbeat_start_failure_allows_next_poll(heartbeat_dispatch, monkeypatch):
    state = heartbeat_dispatch
    first, second = state.job(), state.job()
    state.start_failures = 1
    claims = iter((first, second))

    def claim(db, worker_id):
        try:
            job = next(claims)
        except StopIteration:
            raise KeyboardInterrupt from None
        db.info["data_claim"] = (job.id, job.worker_id, job.execution_token)
        return job.id

    monkeypatch.setattr(worker_module, "SessionLocal", state.Db)
    monkeypatch.setattr(worker_module, "claim_next_job", claim)
    monkeypatch.setattr(worker_module, "worker_identity", lambda: "offline-worker")
    monkeypatch.setattr(worker_module, "scheduler_setting", lambda name, default: default)
    monkeypatch.setattr(worker_module.time, "monotonic", lambda: 0.0)
    with pytest.raises(KeyboardInterrupt):
        worker_module._run_worker_loop()
    assert first.status == "FAILED" and second.status == "RUNNING"
    assert state.threads[0].joins == [] and state.threads[1].joins == [5]
    assert [c for c in state.calls if isinstance(c, tuple)] == [("business", second.id)]
    assert state.publications == ["FAILED"]
    assert all(not db.info for db in state.sessions)


def test_heartbeat_start_failure_cannot_override_lost_cas(heartbeat_dispatch, monkeypatch):
    import app.services.job_execution as execution_module

    state = heartbeat_dispatch
    state.start_failures, state.cas_rows = 1, 0
    job, db = state.job(), state.Db()
    execution = worker_module.current_execution.get()
    progress = worker_module.current_progress.get()

    def lost():
        raise worker_module.JobOwnershipLost("SYNTHETIC_LOST_CAS")

    monkeypatch.setattr(execution_module, "checkpoint", lost)
    with pytest.raises(worker_module.JobOwnershipLost):
        state.dispatch(db, job)
    assert job.status == "RUNNING" and state.calls.count("cas") == 1
    assert state.calls.count("rollback") == 2
    assert state.threads[0].joins == [] and state.threads[0].stop.is_set()
    assert not any(isinstance(call, tuple) for call in state.calls)
    _assert_heartbeat_context_clean(db, execution, progress)


def test_heartbeat_database_errors_do_not_log_connection_details(monkeypatch):
    class Stop:
        waits = 0

        def wait(self, seconds):
            self.waits += 1
            return self.waits > 1

    class OfflineSession:
        def __enter__(self):
            raise OperationalError("synthetic", {}, RuntimeError("PRIVATE_CONNECTION_SENTINEL"))

        def __exit__(self, *args):
            return False

    logs = []
    monkeypatch.setattr(worker_module, "SessionLocal", OfflineSession)
    monkeypatch.setattr(worker_module.logger, "error", lambda fmt, *args: logs.append(
        fmt.format(*args),
    ))
    worker_module._run_heartbeat_loop(uuid4(), "test-worker", Stop(), interval_seconds=1)
    assert len(logs) == 1
    assert "OperationalError" in logs[0]
    assert "PRIVATE_CONNECTION_SENTINEL" not in logs[0]


@pytest.mark.parametrize("status,age,expected", [
    ("RUNNING", 901, True), ("RUNNING", 900, True), ("RUNNING", 30, False),
    ("QUEUED", 2000, False), ("FAILED", 2000, False),
])
def test_job_payload_exposes_stale_heartbeat_without_mutation(monkeypatch, status, age, expected):
    now = datetime.now(UTC)
    job = worker_module.JobRun(
        id=uuid4(), job_type="recalculate", status=status, row_count=0, job_metadata={},
        started_at=now - timedelta(seconds=age), heartbeat_at=now - timedelta(seconds=age),
    )
    monkeypatch.setattr(jobs_api, "scheduler_setting", lambda name, default: 15)
    payload = jobs_api._job_payload(job)
    assert payload["heartbeat_stale"] is expected
    assert payload["status"] == status
    assert job.status == status


class _ScalarResult:
    def __init__(self, value):
        self.value = value

    def scalars(self):
        return self

    def first(self):
        return self.value


def test_worker_claim_waits_for_head_and_sets_ownership() -> None:
    job = SimpleNamespace(
        id=uuid4(),
        status="QUEUED",
        job_type="backfill",
        depends_on_job_id=None,
        job_metadata={"queue_identity": guard_module.data_queue_identity()},
        worker_id=None,
        heartbeat_at=None,
        step=None,
    )

    class FakeDb:
        def __init__(self):
            self.statement = None
            self.commits = 0
            self.info = {}

        def execute(self, statement):
            self.statement = statement
            return _ScalarResult(job)

        def get_bind(self):
            return SimpleNamespace(dialect=SimpleNamespace(name="sqlite"))

        def scalar(self, statement):
            return 0

        def add(self, row):
            return None

        def commit(self):
            self.commits += 1

    db = FakeDb()

    claimed = claim_next_job(db, "worker-a")

    sql = str(db.statement.compile(dialect=postgresql.dialect()))
    assert "FOR UPDATE" in sql and "SKIP LOCKED" not in sql
    assert job.execution_token is not None
    assert job.execution_started_at is not None
    assert claimed == job.id
    assert job.status == "RUNNING"
    assert job.worker_id == "worker-a"
    assert job.heartbeat_at is not None
    assert db.commits == 1


def test_worker_claim_filters_opposing_job_type_when_busy(monkeypatch) -> None:
    class Db:
        def scalar(self, statement):
            return None

        def __init__(self):
            self.statement = None

        def get_bind(self):
            return SimpleNamespace(dialect=SimpleNamespace(name="sqlite"))

        def execute(self, statement):
            self.statement = statement
            return _ScalarResult(None)

    for research_allowed, production_allowed, excluded in (
        (False, True, "RESEARCH_EVAL"),
        (True, False, "recalculate"),
    ):
        monkeypatch.setattr(
            worker_module, "research_can_run", lambda db, value=research_allowed: value
        )
        monkeypatch.setattr(
            worker_module, "production_can_run", lambda db, value=production_allowed: value
        )
        db = Db()
        assert claim_next_job(db, "worker-a") is None
        assert excluded not in db.statement.compile().params["job_type_1"]


def test_atomic_job_guard_uses_postgresql_advisory_lock() -> None:
    class FakeResult:
        def scalar_one(self):
            return None

    class FakeDb:
        def __init__(self):
            self.statement = None

        def get_bind(self):
            return SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))

        def execute(self, statement):
            self.statement = statement
            return FakeResult()

    db = FakeDb()

    guard_module._acquire_ingestion_advisory_lock(db)

    sql = str(db.statement.compile(dialect=postgresql.dialect()))
    assert "pg_advisory_xact_lock" in sql


def test_worker_recalculation_does_not_construct_provider(monkeypatch) -> None:
    job_id = uuid4()
    job = SimpleNamespace(
        id=job_id,
        job_type="recalculate",
        status="RUNNING",
        job_metadata={
            "start": "2026-09-01",
            "end": "2026-09-15",
            "evaluate_signals": False,
            "mode": "manual",
        },
    )
    calls = []

    class FakeDb:
        def get(self, model, key):
            return job

        def rollback(self):
            return None

    monkeypatch.setattr(
        worker_module,
        "market_data_gateway",
        lambda db: (_ for _ in ()).throw(AssertionError("provider must stay lazy")),
    )
    monkeypatch.setattr(worker_module, "_load_dirty_ranges", lambda *args: [])
    monkeypatch.setattr(
        worker_module,
        "run_recalculation",
        lambda db, current, start, end, **kwargs: calls.append((start, end, kwargs)),
    )

    execute_claimed_job(FakeDb(), job_id)

    assert calls[0][0:2] == (date(2026, 9, 1), date(2026, 9, 15))
    assert calls[0][2]["evaluate_signals"] is False


def test_stale_dirty_processing_is_recovered_for_retry(monkeypatch) -> None:
    now = datetime(2026, 9, 15, tzinfo=UTC)
    row = SimpleNamespace(
        status="PROCESSING",
        retry_count=1,
        last_error=None,
        last_failed_at=None,
        processing_started_at=now - timedelta(hours=25),
    )

    class FakeResult:
        def scalars(self):
            return self

        def all(self):
            return [row]

    class FakeDb:
        def __init__(self):
            self.commits = 0

        def execute(self, statement):
            return FakeResult()

        def add(self, value):
            return None

        def commit(self):
            self.commits += 1

    db = FakeDb()

    recovered = recover_stale_processing_ranges(db, stale_hours=24, now=now)

    assert recovered == 1
    assert row.status == "FAILED"
    assert row.retry_count == 2
    assert row.last_error == "stale processing recovered"
    assert row.processing_started_at is None
    assert db.commits == 1


def test_api_enqueue_handlers_no_longer_accept_background_tasks() -> None:
    handlers = [
        jobs_api.enqueue_daily_job,
        jobs_api.enqueue_sync_basic_job,
        jobs_api.enqueue_backfill_job,
        jobs_api.enqueue_recalculate_job,
        jobs_api.enqueue_validate_data_job,
    ]

    assert all(
        "background_tasks" not in inspect.signature(handler).parameters
        for handler in handlers
    )


def test_cancel_queued_job_finishes_without_worker() -> None:
    job = worker_module.JobRun(
        job_type="backfill",
        status="QUEUED",
        row_count=0,
        job_metadata={},
    )
    job.id = uuid4()

    class Db:
        def scalar(self, statement):
            assert "FOR UPDATE" in str(statement)
            return job

        def get(self, model, key):
            return job

        def add(self, row):
            return None

        def commit(self):
            return None

        def refresh(self, row):
            return None

    response = jobs_api.cancel_job(job.id, Db())

    assert response["data"]["status"] == "CANCELLED"
    assert job.cancel_requested is True
    assert job.finished_at is not None


@pytest.mark.parametrize("job_type", ["backfill", "recalculate", "RESEARCH_EVAL"])
def test_cancel_running_job_requests_safe_stop(job_type: str) -> None:
    job = worker_module.JobRun(
        job_type=job_type,
        status="RUNNING",
        row_count=0,
        job_metadata={},
    )
    job.id = uuid4()
    job.execution_token = uuid4() if job_type != "RESEARCH_EVAL" else None

    class Db:
        def scalar(self, statement):
            return job

        def get(self, model, key):
            return job

        def add(self, row):
            return None

        def commit(self):
            return None

        def refresh(self, row):
            return None

    response = jobs_api.cancel_job(job.id, Db())

    assert response["data"]["status"] == "RUNNING"
    assert response["data"]["cancel_requested"] is True
    assert job.step is None  # Cancelling must not overwrite business progress.
    assert response["meta"]["cancel_completed"] is False


def test_cancel_running_unsupported_job_returns_conflict() -> None:
    job = worker_module.JobRun(
        job_type="performance_build",
        status="RUNNING",
        row_count=0,
        job_metadata={},
    )
    job.id = uuid4()

    class Db:
        def scalar(self, statement):
            return job

        def get(self, model, key):
            return job

    with pytest.raises(HTTPException) as exc_info:
        jobs_api.cancel_job(job.id, Db())

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail["code"] == "JOB_TYPE_NOT_CANCELLABLE_WHILE_RUNNING"


def test_dirty_range_cancel_reopens_without_consuming_retry() -> None:
    failed_at = datetime(2026, 9, 1, tzinfo=UTC)
    row = SimpleNamespace(
        status="PROCESSING",
        retry_count=2,
        last_failed_at=failed_at,
        processing_started_at=datetime.now(UTC),
        resolved_at=failed_at,
    )

    class Db:
        def add(self, value):
            return None

        def commit(self):
            return None

    reopen_dirty_ranges_after_cancel(Db(), [row])

    assert row.status == "OPEN"
    assert row.processing_started_at is None
    assert row.resolved_at is None
    assert row.retry_count == 2
    assert row.last_failed_at == failed_at


def test_update_job_refreshes_running_heartbeat() -> None:
    job = SimpleNamespace(
        status="QUEUED",
        finished_at=None,
        heartbeat_at=None,
        step=None,
        row_count=0,
        error_message=None,
        job_metadata={},
    )

    class FakeDb:
        def add(self, row):
            return None

        def commit(self):
            return None

        def refresh(self, row):
            return None

    update_job(FakeDb(), job, status="RUNNING", step="working")

    assert job.heartbeat_at is not None


def test_touch_job_heartbeat_requires_running_owner() -> None:
    class FakeDb:
        def __init__(self):
            self.statement = None
            self.commits = 0

        def execute(self, statement):
            self.statement = statement
            return SimpleNamespace(rowcount=0)

        def commit(self):
            self.commits += 1

    db = FakeDb()
    touched = touch_job_heartbeat(db, uuid4(), "wrong-worker")
    sql = str(db.statement.compile(dialect=postgresql.dialect()))

    assert touched is False
    assert "job_run.status" in sql
    assert "job_run.worker_id" in sql
    assert db.commits == 1


def test_worker_heartbeat_loop_uses_independent_sessions_and_stops(monkeypatch) -> None:
    sessions = []
    touches = []

    class HeartbeatSession:
        def __enter__(self):
            sessions.append(self)
            return self

        def __exit__(self, exc_type, exc, traceback):
            return False

    class StopEvent:
        waits = 0

        def wait(self, interval):
            self.waits += 1
            return self.waits > 2

    monkeypatch.setattr(worker_module, "SessionLocal", HeartbeatSession)
    monkeypatch.setattr(
        worker_module,
        "touch_job_heartbeat",
        lambda db, job_id, worker_id, **kw: touches.append((db, job_id, worker_id)) or True,
    )
    job_id = uuid4()

    worker_module._run_heartbeat_loop(
        job_id,
        "worker-a",
        StopEvent(),
        interval_seconds=0.01,
    )

    assert len(sessions) == 2
    assert len(touches) == 2
    assert all(call[1:] == (job_id, "worker-a") for call in touches)


def test_worker_heartbeat_stops_when_job_is_terminal(monkeypatch) -> None:
    class HeartbeatSession:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            return False

    class StopEvent:
        def wait(self, interval):
            return False

    touches = []
    monkeypatch.setattr(worker_module, "SessionLocal", HeartbeatSession)
    monkeypatch.setattr(
        worker_module,
        "touch_job_heartbeat",
        lambda *args, **kw: touches.append(args) or False,
    )

    worker_module._run_heartbeat_loop(
        uuid4(),
        "worker-a",
        StopEvent(),
        interval_seconds=0.01,
    )

    assert len(touches) == 1
