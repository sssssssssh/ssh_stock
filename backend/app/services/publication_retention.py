"""Controlled retention purge for terminal data_publication_row staging payloads.

Audit ledgers (data_publication), provenance (data_publication_source),
scopes (data_publication_scope), and overwritten preimages (data_publication_preimage)
remain permanently append-only and untouched. Only transient JSONB staging rows
in data_publication_row belonging to terminal PUBLISHED or ABORTED publications
may be purged in bounded batches under the explicit transaction-local GUC guard.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any
from uuid import UUID

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models.data_publication import DataPublication

TERMINAL_STATES: tuple[str, ...] = ("ABORTED", "PUBLISHED")
PURGE_GUC_NAME = "ssh_stock.publication_row_purge_authorized"
DEFAULT_BATCH_SIZE = 50_000
MAX_BATCH_SIZE = 500_000


def _normalize_states(states: Iterable[str]) -> tuple[str, ...]:
    normalized = tuple(dict.fromkeys(str(s).strip().upper() for s in states if str(s).strip()))
    if not normalized:
        raise ValueError("PURGE_STATES_REQUIRED")
    invalid = [state for state in normalized if state not in TERMINAL_STATES]
    if invalid:
        raise ValueError(f"PURGE_INVALID_STATES:{','.join(invalid)}")
    return normalized


def _select_eligible_publications(
    db: Session,
    *,
    states: tuple[str, ...],
    keep_published_latest: int,
) -> list[tuple[UUID, str, Any]]:
    if keep_published_latest < 0:
        raise ValueError("KEEP_PUBLISHED_LATEST_NEGATIVE")
    rows = list(
        db.execute(
            select(
                DataPublication.job_id,
                DataPublication.state,
                DataPublication.created_at,
            )
            .where(DataPublication.state.in_(states))
            .order_by(DataPublication.created_at.desc(), DataPublication.job_id.desc())
        ).all()
    )
    if "PUBLISHED" not in states or keep_published_latest == 0:
        return [(r[0], r[1], r[2]) for r in rows]

    eligible: list[tuple[UUID, str, Any]] = []
    published_seen = 0
    for job_id, state, created_at in rows:
        if state == "PUBLISHED":
            published_seen += 1
            if published_seen <= keep_published_latest:
                continue
        eligible.append((job_id, state, created_at))
    return eligible


def _count_active_preparing(db: Session) -> int:
    return int(
        db.scalar(
            text("SELECT count(*) FROM public.data_publication WHERE state = 'PREPARING'")
        )
        or 0
    )


def purge_terminal_publication_rows(
    db: Session,
    *,
    states: Iterable[str] = TERMINAL_STATES,
    keep_published_latest: int = 0,
    batch_size: int = DEFAULT_BATCH_SIZE,
    dry_run: bool = True,
    reclaim_space: bool = False,
    vacuum_full: bool = False,
) -> dict[str, Any]:
    """Inspect or purge terminal data_publication_row payloads in bounded batches."""
    allowed_states = _normalize_states(states)
    if batch_size < 1 or batch_size > MAX_BATCH_SIZE:
        raise ValueError(f"PURGE_BATCH_SIZE_OUT_OF_RANGE:{batch_size}")
    if vacuum_full:
        reclaim_space = True

    eligible = _select_eligible_publications(
        db,
        states=allowed_states,
        keep_published_latest=keep_published_latest,
    )
    active_preparing = _count_active_preparing(db)

    if dry_run:
        items = []
        with_rows = 0
        for job_id, state, created_at in eligible:
            has_rows = bool(
                db.scalar(
                    text(
                        "SELECT EXISTS("
                        "SELECT 1 FROM public.data_publication_row "
                        "WHERE publication_id = :pid)"
                    ),
                    {"pid": job_id},
                )
            )
            if has_rows:
                with_rows += 1
            items.append(
                {
                    "publication_id": str(job_id),
                    "state": state,
                    "created_at": created_at.isoformat() if created_at is not None else None,
                    "has_staged_rows": has_rows,
                }
            )
        return {
            "dry_run": True,
            "states": list(allowed_states),
            "keep_published_latest": keep_published_latest,
            "active_preparing_count": active_preparing,
            "eligible_publications": len(eligible),
            "publications_with_rows": with_rows,
            "deleted_rows": 0,
            "batches": 0,
            "reclaimed": False,
            "vacuum_mode": None,
            "publications": items,
        }

    # Commit/close any read transaction before batched purge transactions.
    db.commit()

    total_deleted = 0
    total_batches = 0
    purged_items: list[dict[str, Any]] = []

    for job_id, expected_state, created_at in eligible:
        pub_deleted = 0
        pub_batches = 0
        while True:
            db.execute(
                text("SELECT set_config(:guc, 'on', true)"),
                {"guc": PURGE_GUC_NAME},
            )
            current_state = db.scalar(
                text(
                    "SELECT state FROM public.data_publication "
                    "WHERE job_id = :pid FOR KEY SHARE"
                ),
                {"pid": job_id},
            )
            if current_state not in allowed_states:
                db.rollback()
                raise ValueError(
                    f"PURGE_PUBLICATION_STATE_CHANGED:{job_id}:{current_state}"
                )
            result = db.execute(
                text(
                    "DELETE FROM public.data_publication_row "
                    "WHERE ctid IN ("
                    "  SELECT ctid FROM public.data_publication_row "
                    "  WHERE publication_id = :pid "
                    "  LIMIT :batch_size"
                    ")"
                ),
                {"pid": job_id, "batch_size": batch_size},
            )
            deleted_in_batch = max(0, int(getattr(result, "rowcount", 0) or 0))
            db.commit()
            if deleted_in_batch == 0:
                break
            pub_deleted += deleted_in_batch
            pub_batches += 1
            total_deleted += deleted_in_batch
            total_batches += 1
            if deleted_in_batch < batch_size:
                break
        purged_items.append(
            {
                "publication_id": str(job_id),
                "state": expected_state,
                "created_at": created_at.isoformat() if created_at is not None else None,
                "deleted_rows": pub_deleted,
                "batches": pub_batches,
            }
        )

    reclaimed = False
    vacuum_mode: str | None = None
    reclaim_skipped_reason: str | None = None
    if reclaim_space:
        active_now = _count_active_preparing(db)
        db.commit()
        bind = db.get_bind()
        engine = getattr(bind, "engine", bind)
        if vacuum_full and active_now > 0:
            reclaim_skipped_reason = "ACTIVE_PREPARING_PUBLICATION"
            vacuum_mode = "VACUUM_ANALYZE_FALLBACK"
            vacuum_sql = "VACUUM (ANALYZE) public.data_publication_row"
        elif vacuum_full:
            vacuum_mode = "VACUUM_FULL_ANALYZE"
            vacuum_sql = "VACUUM (FULL, ANALYZE) public.data_publication_row"
        else:
            vacuum_mode = "VACUUM_ANALYZE"
            vacuum_sql = "VACUUM (ANALYZE) public.data_publication_row"
        with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
            conn.execute(text(vacuum_sql))
        reclaimed = True

    return {
        "dry_run": False,
        "states": list(allowed_states),
        "keep_published_latest": keep_published_latest,
        "active_preparing_count": active_preparing,
        "eligible_publications": len(eligible),
        "deleted_rows": total_deleted,
        "batches": total_batches,
        "reclaimed": reclaimed,
        "vacuum_mode": vacuum_mode,
        "reclaim_skipped_reason": reclaim_skipped_reason,
        "publications": purged_items,
    }
