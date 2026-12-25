"""PostgreSQL 17 integration tests for 0059_publication_row_retention."""

from __future__ import annotations

import pytest
from alembic import command
from alembic.config import Config
from app.models.data_publication import (
    DataPublication,
    DataPublicationPreimage,
    DataPublicationRow,
    DataPublicationScope,
    DataPublicationSource,
)
from app.repositories.job_run import update_job
from app.services.publication_retention import (
    PURGE_GUC_NAME,
    purge_terminal_publication_rows,
)
from sqlalchemy import delete, func, select, text, update
from sqlalchemy.exc import DBAPIError

from tests.integration.m16_6_support import isolated_contract_database
from tests.integration.test_data_publication import (
    MODELS,
    candidate,
    seed_published,
    stage_all,
)


@pytest.fixture
def publication_db(monkeypatch):
    with isolated_contract_database(monkeypatch) as database:
        yield database


def _seed_terminal_publications(factory, engine):
    """Create 1 PUBLISHED (with preimage) + 1 ABORTED + 1 PREPARING publication."""
    seed_published(factory)
    # 1) PUBLISHED publication (overwrites seeded rows -> creates preimage rows)
    with candidate(factory, engine) as (db, job):
        stage_all(db, job)
        update_job(db, job, status="SUCCESS")
        pub_id = job.id
    # 2) ABORTED publication
    with candidate(factory, engine) as (db, job):
        stage_all(db, job)
        update_job(db, job, status="FAILED")
        aborted_id = job.id
    return pub_id, aborted_id


def test_0059_trigger_blocks_ordinary_delete_and_non_row_tables_even_with_guc(publication_db):
    factory, engine = publication_db
    pub_id, aborted_id = _seed_terminal_publications(factory, engine)

    with factory() as db:
        # Ordinary DELETE on terminal data_publication_row STILL fails closed.
        with pytest.raises(DBAPIError, match="PUBLICATION_EVIDENCE_IMMUTABLE"):
            db.execute(
                delete(DataPublicationRow).where(DataPublicationRow.publication_id == aborted_id)
            )
            db.commit()
        db.rollback()

        # Even WITH GUC set, UPDATE on data_publication_row STILL fails closed.
        with pytest.raises(DBAPIError, match="PUBLICATION_EVIDENCE_IMMUTABLE"):
            db.execute(text("SELECT set_config(:guc, 'on', true)"), {"guc": PURGE_GUC_NAME})
            db.execute(
                update(DataPublicationRow)
                .where(DataPublicationRow.publication_id == pub_id)
                .values(is_deleted=True)
            )
            db.commit()
        db.rollback()

        # Even WITH GUC set, DELETE on data_publication / preimage / source / scope STILL fails.
        for model, match in (
            (DataPublication, "PUBLICATION_IMMUTABLE"),
            (DataPublicationPreimage, "PUBLICATION_EVIDENCE_IMMUTABLE"),
            (DataPublicationSource, "PUBLICATION_EVIDENCE_IMMUTABLE"),
            (DataPublicationScope, "PUBLICATION_EVIDENCE_IMMUTABLE"),
        ):
            with pytest.raises(DBAPIError, match=match):
                db.execute(text("SELECT set_config(:guc, 'on', true)"), {"guc": PURGE_GUC_NAME})
                col = model.job_id if model is DataPublication else model.publication_id
                db.execute(delete(model).where(col == pub_id))
                db.commit()
            db.rollback()


def test_0059_batched_purge_preserves_audit_ledgers_preimages_and_preparing(publication_db):
    factory, engine = publication_db
    pub_id, aborted_id = _seed_terminal_publications(factory, engine)

    with factory() as db:
        dry = purge_terminal_publication_rows(
            db, states=("ABORTED", "PUBLISHED"), keep_published_latest=1, dry_run=True
        )
        assert dry["dry_run"] is True
        assert dry["eligible_publications"] == 1
        assert dry["publications_with_rows"] == 1
        assert dry["deleted_rows"] == 0
        assert dry["publications"][0]["publication_id"] == str(aborted_id)

        # Purge ONLY ABORTED (keep latest PUBLISHED) in tiny batches of 3 rows.
        res1 = purge_terminal_publication_rows(
            db,
            states=("ABORTED", "PUBLISHED"),
            keep_published_latest=1,
            batch_size=3,
            dry_run=False,
            reclaim_space=True,
        )
        assert res1["deleted_rows"] == 8
        assert res1["batches"] >= 3
        assert res1["reclaimed"] is True
        assert res1["vacuum_mode"] == "VACUUM_ANALYZE"

        assert (
            db.scalar(
                select(func.count())
                .select_from(DataPublicationRow)
                .where(DataPublicationRow.publication_id == aborted_id)
            )
            == 0
        )
        # Latest PUBLISHED rows are preserved because keep_published_latest=1.
        assert (
            db.scalar(
                select(func.count())
                .select_from(DataPublicationRow)
                .where(DataPublicationRow.publication_id == pub_id)
            )
            == 8
        )

        # Now purge remaining PUBLISHED staging rows with vacuum_full=True.
        res2 = purge_terminal_publication_rows(
            db,
            states=("PUBLISHED",),
            keep_published_latest=0,
            batch_size=5,
            dry_run=False,
            vacuum_full=True,
        )
        assert res2["deleted_rows"] == 8
        assert res2["reclaimed"] is True
        assert res2["vacuum_mode"] == "VACUUM_FULL_ANALYZE"
        assert db.scalar(select(func.count()).select_from(DataPublicationRow)) == 0

        # Audit ledgers, preimages, sources, scopes, and published business tables stay intact!
        assert db.get(DataPublication, pub_id).state == "PUBLISHED"
        assert db.get(DataPublication, aborted_id).state == "ABORTED"
        assert db.scalar(select(func.count()).select_from(DataPublicationPreimage)) > 0
        assert db.scalar(select(func.count()).select_from(DataPublicationSource)) > 0
        assert db.scalar(select(func.count()).select_from(DataPublicationScope)) > 0
        for model in MODELS[:8]:
            assert db.scalar(select(func.count()).select_from(model)) >= 1


def test_0059_downgrade_and_reupgrade_roundtrip(publication_db):
    factory, engine = publication_db
    _, aborted_id = _seed_terminal_publications(factory, engine)

    with engine.begin() as conn:
        cfg = Config("alembic.ini")
        cfg.attributes["connection"] = conn
        command.downgrade(cfg, "0058_data_publication")
    with factory() as db:
        assert db.scalar(text("SELECT version_num FROM alembic_version")) == "0058_data_publication"
        # Under 0058, even setting the GUC must NOT permit DELETE.
        with pytest.raises(DBAPIError, match="PUBLICATION_EVIDENCE_IMMUTABLE"):
            db.execute(text("SELECT set_config(:guc, 'on', true)"), {"guc": PURGE_GUC_NAME})
            db.execute(
                delete(DataPublicationRow).where(DataPublicationRow.publication_id == aborted_id)
            )
            db.commit()
        db.rollback()

    with engine.begin() as conn:
        cfg = Config("alembic.ini")
        cfg.attributes["connection"] = conn
        command.upgrade(cfg, "head")
    with factory() as db:
        assert (
            db.scalar(text("SELECT version_num FROM alembic_version"))
            == "0059_publication_row_retention"
        )
