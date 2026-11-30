"""Small correctness fixture in the existing CI PG17; not one of the nine arms."""

import json

from app.core.config import get_settings
from app.models.data_publication import DataPublication
from app.models.job import JobRun
from app.services import job_worker
from app.services.recalculation import create_recalculation_job

from scripts.factor02_measurement import FLAGS, Evidence
from scripts.v14_test_database import isolated_v14_database
from tests.integration.test_business_recalc_performance import seed


def test_actual_worker_instrumentation_keeps_business_and_finally(monkeypatch):
    with isolated_v14_database(monkeypatch) as (factory, engine):
        days = seed(factory, include_closed=False, history_days=420)
        monkeypatch.setattr(job_worker, "SessionLocal", factory)
        for flag in FLAGS:
            monkeypatch.setattr(get_settings(), flag, False)
        evidence = Evidence()
        evidence.install(monkeypatch, engine)
        try:
            with factory() as db:
                evidence.begin_root()
                with evidence.phase("task_control", "enqueue"):
                    job = create_recalculation_job(db, start=days[-2], end=days[-1],
                                                   evaluate_signals=False, mode="manual")
                    evidence.root_id = str(job.id)
                assert job_worker.claim_next_job(db, "factor02-ci") == job.id
                db.refresh(job)
                with evidence.phase("business", "worker.execute"):
                    job_worker.execute_claimed_job(db, job.id, expected_worker=job.worker_id,
                                                  expected_token=job.execution_token)
                snapshot = evidence.freeze_root()
                frozen = evidence.serializable_root()
                db.expire_all()
                assert db.get(JobRun, job.id).status == "SUCCESS"
                assert db.get(DataPublication, job.id).state == "PUBLISHED"
                assert evidence.root_snapshot == snapshot
                assert evidence.serializable_root() == frozen
                assert frozen["rr_no_candidate_leak"]
                stages = {v["stage"] for v in frozen["intervals"]}
                assert {"worker.execute", "worker.cleanup", "raw.preflight", "candidate.prepare",
                        "candidate.lookup", "candidate.store", "dataframe.construct",
                        "engine.factors.compute", "publication.total"} <= stages
                assert frozen["worker_finally_seconds"] is not None
                assert frozen["sql_attempts"]["SELECT"] > 0
                assert any(v["domain"] == "task_control" for v in frozen["sql"])
                assert json.loads(json.dumps(frozen)) == frozen
        finally:
            evidence.close()
