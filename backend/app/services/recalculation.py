import uuid
from datetime import date, timedelta
from typing import Any

from loguru import logger
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.db import database_error_summary
from app.models.job import JobRun
from app.models.market_data import DataDirtyRange, TradeCalendar
from app.repositories.job_run import cancel_requested, finish_cancelled, update_job
from app.services.analysis_identity import (
    FACTOR_CALC_VERSION,
    MARKET_CALC_VERSION,
    OPPORTUNITY_CALC_VERSION,
    SECTOR_CALC_VERSION,
    THEME_CALC_VERSION,
    TREND_CALC_VERSION,
    analysis_strategy_hash,
)
from app.services.calc_metadata import config_hash
from app.services.calculation_policy import effective_flag, recalc_latency_opt_enabled
from app.services.calculation_progress import ProgressStep
from app.services.dirty import (
    mark_dirty_ranges_failed,
    mark_dirty_ranges_processing,
    mark_dirty_ranges_resolved,
    reopen_dirty_ranges_after_cancel,
)
from app.services.factors import FactorService
from app.services.job_execution import checkpoint, preserve_execution_on_disconnect
from app.services.market import MarketService
from app.services.opportunity import OpportunityService
from app.services.quality.daily_quality import DataQualityError, validate_cross_table_range
from app.services.quality.raw_completeness import check_raw_completeness
from app.services.research import SignalEvaluationService
from app.services.sector import SectorService
from app.services.theme import ThemeFactorService
from app.services.trade_status import TradeStatusService
from app.services.trading_calendar_guard import require_recalculation_days
from app.services.trend import TrendService
from app.services.warmup_reuse import resolve_recalculation_warmup_start


def run_recalculation(
    db: Session,
    job: JobRun,
    start: date,
    end: date,
    *,
    evaluate_signals: bool,
    mode: str = "manual",
    dirty_ranges: list[DataDirtyRange] | None = None,
) -> None:
    dirty_ranges = dirty_ranges or []
    settings = get_settings()
    hash_value = analysis_strategy_hash(settings.strategy)
    opportunity_hash = config_hash(settings.opportunity_config)
    metadata: dict[str, Any] = {
        "source": mode,
        "mode": mode,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "evaluate_signals": evaluate_signals,
        "calc_run_id": str(job.id),
        "config_hash": hash_value,
        "strategy_config_hash": hash_value,
        "opportunity_config_hash": opportunity_hash,
        "factor_calc_version": FACTOR_CALC_VERSION,
        "market_calc_version": MARKET_CALC_VERSION,
        "sector_calc_version": SECTOR_CALC_VERSION,
        "theme_calc_version": THEME_CALC_VERSION,
        "trend_calc_version": TREND_CALC_VERSION,
        "opportunity_calc_version": OPPORTUNITY_CALC_VERSION,
        "dirty_range_ids": [row.id for row in dirty_ranges],
        "dirty_start_date": start.isoformat() if mode == "dirty_repair" else None,
        "recalc_end_date": end.isoformat() if mode == "dirty_repair" else None,
        "stage": "starting",
        "progress_pct": 0,
    }
    total_rows = 0
    input_window = None
    try:
        checkpoint()
        metadata["stage"] = "trading_calendar"
        require_recalculation_days(db, start, end)
        analysis_start = _factor_warmup_start(db, start)
        metadata["analysis_warmup_start"] = analysis_start.isoformat()
        metadata["factor_warmup_start"] = analysis_start.isoformat()
        metadata = {**metadata, "stage": "raw_prerequisites"}
        logger.info("recalculation raw prerequisites started job_id={}", job.id)
        progress = ProgressStep("recalculation.raw_prerequisites", "validate")
        progress.report("query", log=True)
        validate_recalculation_raw_prerequisites(
            db,
            analysis_start,
            end,
            strategy=settings.strategy,
        )
        progress.report("complete", advanced=True, log=True)
        warmup_decision = resolve_recalculation_warmup_start(
            db,
            start=start,
            end=end,
            analysis_start=analysis_start,
            mode=mode,
            dirty_ranges=dirty_ranges,
            strategy=settings.strategy,
            algo_version=getattr(settings, "algo_version", ""),
            enabled=recalc_latency_opt_enabled(settings),
        )
        stage_start = warmup_decision.effective_start
        metadata = {
            **metadata,
            "warmup_reused": warmup_decision.reused,
            "warmup_reuse_reason": warmup_decision.reason,
            "effective_stage_start": stage_start.isoformat(),
        }
        if warmup_decision.reused:
            logger.info(
                "recalculation reusing verified published warmup job_id={} "
                "analysis_start={} stage_start={} warmup_days={}",
                job.id,
                analysis_start,
                stage_start,
                warmup_decision.warmup_days,
            )
        if (
            not dirty_ranges
            and mode == "manual"
            and getattr(job, "started_at", None) is not None
        ):
            dirty_ranges = list(
                db.scalars(
                    select(DataDirtyRange).where(
                        DataDirtyRange.status == "OPEN",
                        DataDirtyRange.dirty_start_date >= start,
                        DataDirtyRange.dirty_end_date <= end,
                        DataDirtyRange.created_at <= job.started_at,
                    )
                )
            )
            if dirty_ranges:
                metadata = {**metadata, "dirty_range_ids": [row.id for row in dirty_ranges]}
        if dirty_ranges:
            mark_dirty_ranges_processing(db, dirty_ranges)
        metadata = {**metadata, "stage": "trade_status", "progress_pct": 4}
        update_job(
            db,
            job,
            status="RUNNING",
            step="80 calculate trade status",
            row_count=total_rows,
            metadata=metadata,
        )
        total_rows += TradeStatusService(db).recalc(
            stage_start,
            end,
            calc_run_id=job.id,
        )
        factor_chunks = _month_chunks(stage_start, end)
        factor_service = FactorService(db)
        if effective_flag(settings, "factor_input_reuse_enabled"):
            from app.services.factors.input_window import FactorInputWindow

            if settings.ab_merge_read_enabled:
                raise ValueError("FACTOR_INPUT_REUSE_AB_EXPERIMENT_CONFLICT")
            input_window = FactorInputWindow(db, job.id, settings)
            factor_service.input_window = input_window
            input_window.root.factor_input_windows = [
                *getattr(input_window.root, "factor_input_windows", []), input_window,
            ]
        for index, (chunk_start, chunk_end) in enumerate(factor_chunks, start=1):
            if _stop_if_cancelled(db, job, metadata, dirty_ranges):
                return
            start_progress = round(8 + ((index - 1) / len(factor_chunks)) * 52, 1)
            chunk_metadata = {
                **metadata,
                "stage": "factors",
                "progress_pct": start_progress,
                "factor_chunk_index": index,
                "factor_chunk_count": len(factor_chunks),
                "factor_chunk_start": chunk_start.isoformat(),
                "factor_chunk_end": chunk_end.isoformat(),
            }
            metadata = chunk_metadata
            update_job(
                db,
                job,
                status="RUNNING",
                step=f"90 factors {chunk_start}..{chunk_end}",
                row_count=total_rows,
                metadata=chunk_metadata,
            )
            total_rows += factor_service.recalc(chunk_start, chunk_end, calc_run_id=job.id)
            metadata = {
                **chunk_metadata,
                "progress_pct": round(8 + (index / len(factor_chunks)) * 52, 1),
                "last_completed_stage": "factors",
                "last_completed_start": chunk_start.isoformat(),
                "last_completed_end": chunk_end.isoformat(),
            }
            update_job(
                db,
                job,
                status="RUNNING",
                step=f"90 factors done {chunk_end}",
                row_count=total_rows,
                metadata=metadata,
            )

        if input_window is not None:
            input_window.close()
        metadata = {**metadata, "stage": "market", "progress_pct": 65}
        update_job(
            db,
            job,
            step="100 calculate market score",
            row_count=total_rows,
            metadata=metadata,
        )
        total_rows += MarketService(db).recalc(stage_start, end, calc_run_id=job.id)

        metadata = {**metadata, "stage": "sectors", "progress_pct": 78}
        update_job(
            db,
            job,
            step="110 calculate sector heat",
            row_count=total_rows,
            metadata=metadata,
        )
        total_rows += SectorService(db).recalc(stage_start, end, calc_run_id=job.id)

        theme_chunks = _month_chunks(start, end)
        theme_service = ThemeFactorService(db)
        for index, (chunk_start, chunk_end) in enumerate(theme_chunks, start=1):
            if _stop_if_cancelled(db, job, metadata, dirty_ranges):
                return
            metadata = {
                **metadata,
                "stage": "themes",
                "progress_pct": round(82 + (index / len(theme_chunks)) * 4, 1),
                "theme_chunk_index": index,
                "theme_chunk_count": len(theme_chunks),
                "theme_chunk_start": chunk_start.isoformat(),
                "theme_chunk_end": chunk_end.isoformat(),
            }
            update_job(
                db,
                job,
                step=f"115 theme heat {chunk_start}..{chunk_end}",
                row_count=total_rows,
                metadata=metadata,
            )
            total_rows += theme_service.recalc(chunk_start, chunk_end, calc_run_id=job.id)
            metadata = {**metadata, "last_completed_stage": "themes",
                        "last_completed_start": chunk_start.isoformat(),
                        "last_completed_end": chunk_end.isoformat()}
            update_job(db, job, step=f"115 theme heat done {chunk_end}",
                       row_count=total_rows, metadata=metadata)

        if _stop_if_cancelled(db, job, metadata, dirty_ranges):
            return
        metadata = {**metadata, "stage": "states", "progress_pct": 90}
        update_job(
            db,
            job,
            step="120 calculate trend states",
            row_count=total_rows,
            metadata=metadata,
        )
        trend_rows = TrendService(db).recalc(stage_start, end, calc_run_id=job.id)
        total_rows += trend_rows["states"] + trend_rows["signals"]

        opportunity_chunks = _month_chunks(start, end)
        opportunity_service = OpportunityService(db)
        for index, (chunk_start, chunk_end) in enumerate(opportunity_chunks, start=1):
            if _stop_if_cancelled(db, job, metadata, dirty_ranges):
                return
            metadata = {
                **metadata,
                "stage": "opportunities",
                "progress_pct": round(90 + (index / len(opportunity_chunks)) * 3, 1),
                "opportunity_chunk_index": index,
                "opportunity_chunk_count": len(opportunity_chunks),
                "opportunity_chunk_start": chunk_start.isoformat(),
                "opportunity_chunk_end": chunk_end.isoformat(),
            }
            update_job(
                db,
                job,
                step=f"130 opportunities {chunk_start}..{chunk_end}",
                row_count=total_rows,
                metadata=metadata,
            )
            total_rows += opportunity_service.recalc(
                chunk_start, chunk_end, calc_run_id=job.id
            )
            metadata = {**metadata, "last_completed_stage": "opportunities",
                        "last_completed_start": chunk_start.isoformat(),
                        "last_completed_end": chunk_end.isoformat()}
            update_job(db, job, step=f"130 opportunities done {chunk_end}",
                       row_count=total_rows, metadata=metadata)

        if _stop_if_cancelled(db, job, metadata, dirty_ranges):
            return

        metadata = {**metadata, "stage": "cross_table_quality", "progress_pct": 94}
        update_job(
            db,
            job,
            step="180 validate cross table quality",
            row_count=total_rows,
            metadata=metadata,
        )
        progress = ProgressStep("recalculation.cross_table_quality", "validate")
        progress.report("query", log=True)
        cross_table_quality = validate_cross_table_range(
            db,
            start,
            end,
            job_id=job.id,
            strategy=settings.strategy,
        )
        progress.report("complete", advanced=True, log=True)
        metadata = {**metadata, **cross_table_quality.as_metadata()}
        if cross_table_quality.has_error:
            raise DataQualityError(
                "cross table quality failed: "
                f"dates={cross_table_quality.error_dates[:100]} "
                f"datasets={cross_table_quality.error_datasets}"
            )
        metadata = {
            **metadata,
            "last_completed_stage": "cross_table_quality",
            "last_completed_start": start.isoformat(),
            "last_completed_end": end.isoformat(),
        }

        if evaluate_signals:
            metadata = {**metadata, "stage": "signal_eval", "progress_pct": 96}
            update_job(
                db,
                job,
                step="190 evaluate signals",
                row_count=total_rows,
                metadata=metadata,
            )
            progress = ProgressStep("recalculation.signal_eval", "compute")
            progress.report("compute", log=True)
            signal_eval_rows = SignalEvaluationService(db).evaluate(start=start, end=end)
            progress.report("complete", advanced=True, log=True)
            metadata = {
                **metadata,
                "signal_eval": signal_eval_rows,
                "last_completed_stage": "signal_eval",
                "last_completed_start": start.isoformat(),
                "last_completed_end": end.isoformat(),
            }
            total_rows += signal_eval_rows["evaluated"]

        if dirty_ranges:
            mark_dirty_ranges_resolved(db, dirty_ranges)
        update_job(
            db,
            job,
            status="SUCCESS",
            step="200 recalculation complete",
            row_count=total_rows,
            metadata={**metadata, "stage": "success", "progress_pct": 100},
        )
    except Exception as exc:
        committed = (
            db.info.pop("committed_terminal_success", None) if hasattr(db, "info") else None
        )
        if (
            isinstance(committed, dict)
            and committed.get("job_id") == str(job.id)
            and committed.get("execution_token") == str(getattr(job, "execution_token", None))
        ):
            # Terminal SUCCESS is already committed for this execution identity;
            # never mark dirty ranges failed or attempt to overwrite Job as FAILED.
            obs_err = db.info.get("post_commit_observation_error") if hasattr(db, "info") else None
            logger.error(
                "recalculation post-commit observation error job_id={} op={} type={}",
                job.id,
                (obs_err or {}).get("operation"),
                type(exc).__name__,
            )
            raise
        preserve_execution_on_disconnect(exc)
        # A disconnected transaction cannot be reused, even to record its failure.
        # Already committed stages and quality evidence are not rolled back here.
        pub_ctx = db.info.pop("publication_failure_context", None) if hasattr(db, "info") else None
        term_ctx = db.info.pop("terminal_failure_context", None) if hasattr(db, "info") else None
        if isinstance(pub_ctx, dict) and pub_ctx.get("job_id") not in (None, str(job.id)):
            pub_ctx = None
        if isinstance(term_ctx, dict) and term_ctx.get("job_id") not in (None, str(job.id)):
            term_ctx = None
        message = (
            database_error_summary(exc)
            if isinstance(exc, SQLAlchemyError) else str(exc)
        )
        raw_sqlstate = getattr(getattr(exc, "orig", None), "sqlstate", None)
        failed_sqlstate = (
            raw_sqlstate
            if isinstance(raw_sqlstate, str) and len(raw_sqlstate) == 5 and raw_sqlstate.isalnum()
            else (pub_ctx or {}).get("sqlstate")
        )
        if isinstance(pub_ctx, dict) and pub_ctx.get("entered_publication"):
            failed_stage = "publication"
            failed_operation = pub_ctx.get("operation")
            failed_table = pub_ctx.get("table_name")
            publication_result = pub_ctx.get("publication_result", "ABORTED")
        elif isinstance(term_ctx, dict):
            failed_stage = term_ctx.get("stage", "finalize")
            failed_operation = term_ctx.get("operation")
            failed_table = term_ctx.get("table_name")
            publication_result = term_ctx.get("publication_result")
        else:
            failed_stage = metadata.get("stage")
            failed_operation = None
            failed_table = None
            publication_result = None
        if publication_result == "PUBLISHED":
            publication_result = "UNCOMMITTED_ROLLED_BACK"
        failure_meta = {
            **metadata,
            "failed_stage": failed_stage,
            "stage": "failed",
            **({"failed_operation": failed_operation} if failed_operation is not None else {}),
            **({"failed_table": failed_table} if failed_table is not None else {}),
            **({"failed_sqlstate": failed_sqlstate} if failed_sqlstate is not None else {}),
            **(
                {"publication_result": publication_result}
                if publication_result is not None else {}
            ),
        }
        try:
            db.rollback()
            if dirty_ranges:
                mark_dirty_ranges_failed(db, dirty_ranges, message)
            update_job(
                db, job, status="FAILED", step="recalculation failed",
                error_message=message, row_count=total_rows,
                metadata=failure_meta,
            )
        except SQLAlchemyError as recording_error:
            # The database may still be offline. Preserve the first exception;
            # normal stale recovery must reconcile any unrecorded failure later.
            logger.error("recalculation failure recording unavailable type={}",
                         type(recording_error).__name__)
            try:
                db.rollback()
            except SQLAlchemyError as rollback_error:
                logger.error("recalculation rollback unavailable type={}",
                             type(rollback_error).__name__)
        raise
    finally:
        if input_window is not None:
            input_window.close()


def validate_recalculation_raw_prerequisites(
    db: Session,
    start: date,
    end: date,
    *,
    strategy: dict[str, Any] | None = None,
) -> None:
    open_dates = list(
        db.execute(
            select(TradeCalendar.cal_date)
            .where(
                TradeCalendar.cal_date >= start,
                TradeCalendar.cal_date <= end,
                TradeCalendar.is_open.is_(True),
            )
            .order_by(TradeCalendar.cal_date)
        )
        .scalars()
        .all()
    )
    failures: list[str] = []
    if effective_flag(get_settings(), "raw_preflight_batch_enabled"):
        from app.services.quality.raw_range import check_raw_range

        results = check_raw_range(db, open_dates, strategy=strategy)
    else:
        results = (check_raw_completeness(db, day, strategy=strategy, persist=False)
                   for day in open_dates)
    for trade_date, result in zip(open_dates, results, strict=True):
        if not result.is_complete:
            statuses = result.as_metadata()["current_day_datasets"]
            failed = {
                dataset: status
                for dataset, status in statuses.items()
                if (
                    (dataset in {"index_daily", "stock_st", "suspend_d"} and status != "PASS")
                    or (
                        dataset not in {"index_daily", "stock_st", "suspend_d"}
                        and status not in {"PASS", "WARNING"}
                    )
                )
            }
            failures.append(f"trade_date={trade_date} failed_datasets={failed} statuses={statuses}")
    if failures:
        detail = "; ".join(failures[:20])
        raise DataQualityError(
            "recalculation raw prerequisites failed; run backfill first. "
            f"dates/datasets/statuses={detail}"
        )


def _stop_if_cancelled(
    db: Session,
    job: JobRun,
    metadata: dict[str, Any],
    dirty_ranges: list[DataDirtyRange] | None = None,
) -> bool:
    checkpoint()
    try:
        requested = cancel_requested(db, job.id)
    except AttributeError:
        requested = bool(getattr(job, "cancel_requested", False))
    if not requested:
        return False
    if dirty_ranges:
        reopen_dirty_ranges_after_cancel(db, dirty_ranges)
    finish_cancelled(db, job, metadata={**metadata, "stage": "cancelled"})
    return True


def _factor_warmup_start(
    db: Session,
    start: date,
    *,
    trading_days: int = 250,
) -> date:
    dates = list(
        db.execute(
            select(TradeCalendar.cal_date)
            .where(
                TradeCalendar.cal_date <= start,
                TradeCalendar.is_open.is_(True),
            )
            .order_by(TradeCalendar.cal_date.desc())
            .limit(trading_days + 1)
        )
        .scalars()
        .all()
    )
    return min(dates) if dates else start


def _month_chunks(start: date, end: date) -> list[tuple[date, date]]:
    chunks: list[tuple[date, date]] = []
    current = start
    while current <= end:
        if current.month == 12:
            next_month = date(current.year + 1, 1, 1)
        else:
            next_month = date(current.year, current.month + 1, 1)
        chunk_end = min(end, next_month - timedelta(days=1))
        chunks.append((current, chunk_end))
        current = chunk_end + timedelta(days=1)
    return chunks


def create_recalculation_job(
    db: Session,
    *,
    start: date,
    end: date,
    evaluate_signals: bool,
    mode: str,
    dirty_ranges: list[DataDirtyRange] | None = None,
    job_id: uuid.UUID | None = None,
) -> JobRun:
    from app.services.job_guard import create_queued_ingestion_job

    dirty_ranges = dirty_ranges or []
    settings = get_settings()
    job = create_queued_ingestion_job(
        db,
        "recalculate",
        end,
        step="queued from scheduler" if mode == "dirty_repair" else "queued from catchup",
        metadata={
            "source": mode,
            "mode": mode,
            "start": start.isoformat(),
            "end": end.isoformat(),
            "evaluate_signals": evaluate_signals,
            "calc_run_id": str(job_id) if job_id else None,
            "config_hash": analysis_strategy_hash(settings.strategy),
            "dirty_range_ids": [row.id for row in dirty_ranges],
            "progress_pct": 0,
        },
    )
    return job
