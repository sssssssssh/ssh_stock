"""Candidate patches are private; only one CAS transaction may change published tables.

No business calculation lives here. Session-private typed views let the existing
calculators read their own checkpoints without copying all published history.
"""

import json
import re
from datetime import UTC, date, datetime
from functools import lru_cache
from time import monotonic
from time import monotonic as _diag_monotonic
from uuid import UUID

from sqlalchemy import Integer, MetaData, String, func, select, text, tuple_, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from sqlalchemy.sql import visitors
from sqlalchemy.sql.elements import BindParameter

from app.models import market_data as m
from app.models.data_publication import (
    DataPublication,
    DataPublicationRow,
    DataPublicationScope,
    DataPublicationSource,
)
from app.models.job import JobRun
from app.services.calculation_progress import ProgressStep
from app.services.job_execution import (
    JobCancelled,
    JobOwnershipLost,
    checkpoint,
    current_execution,
)
from app.services.job_guard import data_queue_identity, scheduler_setting
from app.services.performance_diagnostics import observed

MODELS = (
    m.StockTradeStatusDaily,
    m.StockFactorDaily,
    m.MarketDaily,
    m.SectorFactorDaily,
    m.ThemeFactorDaily,
    m.StockStateDaily,
    m.StockOpportunityDaily,
    m.StrategySignal,
    m.SignalForwardEval,
    m.DataQualityDaily,
)
REGISTRY = {model.__tablename__: model for model in MODELS}
KEYS = {model.__tablename__: tuple(c.name for c in model.__table__.primary_key) for model in MODELS}
KEYS.update(
    strategy_signal=("trade_date", "ts_code", "signal_type", "algo_version"),
    signal_forward_eval=("signal_id", "eval_version", "entry_basis"),
    data_quality_daily=("trade_date", "dataset"),
)
CORE = set(REGISTRY) - {"signal_forward_eval", "data_quality_daily"}
RAW_QUALITY = {
    "stock_daily",
    "adj_factor",
    "daily_basic",
    "index_daily",
    "stock_st",
    "suspend_d",
    "stk_limit",
    "ths_theme_daily",
    "ths_theme_moneyflow",
    "ths_theme_limit",
    "stock_adj_factor",
    "stock_daily_basic",
    "stock_st_daily",
    "stock_suspend_daily",
    "stock_limit_daily",
    "theme_daily",
    "theme_moneyflow_daily",
    "theme_limit_daily",
    "ths_theme_member_snapshot",
    "ths_theme_catalog",
}


CANDIDATE_ANALYZE_TARGET_TABLE = "stock_trade_status_daily"
CANDIDATE_ANALYZE_ROW_THRESHOLD = 10_000
CANDIDATE_ANALYZE_LOCK_TIMEOUT_MS = 200
CANDIDATE_ANALYZE_STATEMENT_TIMEOUT_MS = 5_000
CANDIDATE_ANALYZE_SAVEPOINT = "b1a_candidate_analyze"

_PG_TIMEOUT_RE = re.compile(r"^\s*(\d+)\s*(us|ms|s|min|h|d)?\s*$")
_PG_TIMEOUT_UNIT_MS = {
    None: 1,
    "ms": 1,
    "s": 1_000,
    "min": 60_000,
    "h": 3_600_000,
    "d": 86_400_000,
}


def _parse_pg_timeout_ms(setting: str) -> int:
    """Parse PostgreSQL current_setting('*_timeout') into integer milliseconds (0 = unlimited)."""
    match = _PG_TIMEOUT_RE.match(str(setting or "").strip())
    if not match:
        raise ValueError(f"UNPARSEABLE_PG_TIMEOUT: {setting!r}")
    amount = int(match.group(1))
    unit = match.group(2)
    if amount == 0:
        return 0
    if unit == "us":
        return max(1, (amount + 999) // 1000)
    return amount * _PG_TIMEOUT_UNIT_MS[unit]


def _classify_recoverable_analyze_error(exc: Exception) -> str | None:
    """Whitelist ONLY explicit PG17 lock/statement timeouts from the ANALYZE statement."""
    orig = getattr(exc, "orig", None)
    if orig is None:
        return None
    sqlstate = getattr(orig, "sqlstate", None)
    primary = getattr(getattr(orig, "diag", None), "message_primary", None)
    if sqlstate == "55P03" and primary == "canceling statement due to lock timeout":
        return "skipped_lock_timeout"
    if sqlstate == "57014" and primary == "canceling statement due to statement timeout":
        return "skipped_statement_timeout"
    return None


def _json_default(value):
    return value.isoformat() if isinstance(value, (date, datetime)) else str(value)


def _json(value):
    return json.loads(
        json.dumps(
            value,
            default=_json_default,
            allow_nan=False,
        )
    )


@lru_cache
def published_table(model):
    """The one stable published-slice resolver, including legacy NULL provenance."""
    return model.__table__.to_metadata(MetaData(), schema="public")


def workspace(db):
    return db.info.get("publication_workspace") if isinstance(db, Session) else None


class PublicationWorkspace:
    def __init__(self, db: Session, job: JobRun):
        self.db, self.job_id, self.token = db, job.id, job.execution_token
        self.original_bind = db.get_bind()
        self.connection = None
        self.ready = False
        self._job_type = getattr(job, "job_type", None)
        self._parent_job_id = getattr(job, "parent_job_id", None)
        self._trade_status_rows_stored = 0
        self._trade_status_analyze_attempted = False

    def open(self):
        db = self.db
        db.commit()
        # Pin a physical connection across checkpoint commits. Never return a
        # connection carrying pg_temp candidate views to an ordinary reader.
        self.connection = self.original_bind.engine.connect()
        db.bind = self.connection
        db.info["publication_workspace"] = self
        db.info["calculation_job_id"] = self.job_id
        db.add(
            DataPublication(
                job_id=self.job_id,
                execution_token=self.token,
                state="PREPARING",
                identity=data_queue_identity(),
                row_counts={},
            )
        )
        db.flush()
        self.register_source(self.job_id)
        from app.services.calculation_policy import entity_lookup_opt_enabled

        use_entity_lookup = entity_lookup_opt_enabled()
        for name, model in REGISTRY.items():
            columns = []
            for col in model.__table__.columns:
                if col.name == "trade_date":
                    columns.append('s.trade_date AS "trade_date"')
                elif col.name == "ts_code":
                    columns.append('s.entity_key AS "ts_code"')
                else:
                    columns.append(f'r."{col.name}"')
            key = ",".join(f'p."{c}"' for c in KEYS[name])
            published_columns = ",".join(f'p."{c.name}"' for c in model.__table__.columns)
            # Names are solely from the static model registry; UUID is generated
            # by PostgreSQL-backed claim, never arbitrary user SQL.
            if use_entity_lookup and "trade_date" in KEYS[name] and "ts_code" in KEYS[name]:
                published_branch = f"""SELECT {published_columns} FROM public."{name}" p
                LEFT JOIN LATERAL (
                  SELECT 1 AS _pub_hit FROM public.data_publication_row s
                  WHERE s.publication_id = '{self.job_id}'::uuid AND s.table_name = '{name}'
                    AND s.trade_date = p.trade_date AND s.entity_key = p.ts_code
                    AND s.row_key = jsonb_build_array({key})
                  UNION ALL
                  SELECT 1 AS _pub_hit FROM public.data_publication_row s
                  WHERE s.publication_id = '{self.job_id}'::uuid AND s.table_name = '{name}'
                    AND s.trade_date = p.trade_date AND s.entity_key IS NULL
                    AND s.row_key = jsonb_build_array({key})
                    AND EXISTS (
                      SELECT 1 FROM public.data_publication_row _nl
                      WHERE _nl.publication_id = '{self.job_id}'::uuid
                        AND _nl.table_name = '{name}'
                        AND _nl.entity_key IS NULL
                    )
                  OFFSET 0
                ) _pub_ov ON true
                WHERE _pub_ov._pub_hit IS NULL"""
            else:
                published_branch = f"""SELECT {published_columns} FROM public."{name}" p
                WHERE NOT EXISTS (
                  SELECT 1 FROM public.data_publication_row s
                  WHERE s.publication_id = '{self.job_id}'::uuid AND s.table_name = '{name}'
                    AND s.row_key = jsonb_build_array({key}))"""
            db.execute(
                text(f"""CREATE TEMP VIEW "{name}" AS
                SELECT {",".join(columns)} FROM public.data_publication_row s
                CROSS JOIN LATERAL jsonb_populate_record(NULL::public."{name}", s.row_data) r
                WHERE s.publication_id = '{self.job_id}'::uuid AND s.table_name = '{name}'
                  AND NOT s.is_deleted
                UNION ALL {published_branch}""")
            )
        self.db.execute(
            update(JobRun)
            .where(
                JobRun.id == self.job_id,
                JobRun.status == "RUNNING",
                JobRun.execution_token == self.token,
            )
            .values(
                job_metadata=JobRun.job_metadata.op("||")(
                    {"publication": {"state": "PREPARING", "identity": str(self.job_id)}}
                )
            )
            .execution_options(synchronize_session=False)
        )
        db.commit()
        self.ready = True

    def close(self):
        db = self.db
        try:
            db.rollback()
            if self.connection is not None:
                for name in REGISTRY:
                    self.connection.execute(text(f'DROP VIEW IF EXISTS pg_temp."{name}"'))
                self.connection.commit()
        except Exception:
            if self.connection is not None:
                self.connection.invalidate()
            raise
        finally:
            for input_window in getattr(self, "factor_input_windows", []):
                input_window.close()
            self.factor_input_windows = []
            if self.connection is not None:
                self.connection.close()
            db.bind = self.original_bind
            db.info.pop("publication_workspace", None)
            db.info.pop("calculation_job_id", None)

    def register_source(self, identity, *, invalidate=False):
        owner = self.db.get(JobRun, identity)
        if owner is None or (owner.id != self.job_id and owner.parent_job_id != self.job_id):
            raise JobOwnershipLost("PUBLICATION_SOURCE_NOT_OWNED")
        statement = insert(DataPublicationSource).values(
            publication_id=self.job_id, source_job_id=identity, role="CANDIDATE"
        )
        self.db.execute(statement.on_conflict_do_update(
            index_elements=["publication_id", "source_job_id"],
            set_={"validated_at": None, "validation": None},
        ) if invalidate else statement.on_conflict_do_nothing())
        if invalidate:
            cached = self.db.identity_map.get(self.db.identity_key(
                DataPublicationSource, (self.job_id, identity),
            ))
            if cached is not None:
                self.db.expire(cached, ["validated_at", "validation"])

    def _lookup(self, model, payload, *, public=False):
        if not public:
            return self._lookup_batch(model, payload)[0]
        table = published_table(model) if public else model.__table__
        keys = KEYS[model.__tablename__]
        values = [tuple(row[k] for k in keys) for row in payload]
        condition = (
            table.c[keys[0]].in_([k[0] for k in values])
            if len(keys) == 1
            else tuple_(*(table.c[k] for k in keys)).in_(values)
        )
        selected = list(table.c)
        if public:
            selected.append(func.to_jsonb(table.table_valued()).label("_publication_base"))
        return {
            tuple(row[k] for k in keys): dict(row)
            for row in self.db.execute(select(*selected).where(condition)).mappings()
        }

    @observed(
        "candidate.query")
    def _lookup_batch(self, model, payload):
        """Resolve only the requested keys; never re-evaluate the overlay view.

        Populate the matched candidate through the native composite type so date,
        UUID, Decimal, defaults and NULL retain the old typed-view behavior.
        Tombstones hide public rows, but the public preimage remains available.
        """
        name = model.__tablename__
        if REGISTRY.get(name) is not model:
            raise ValueError("PUBLICATION_MODEL_NOT_REGISTERED")
        if not payload:
            return {}, {}, None
        keys = KEYS[name]
        requested = [{key: row[key] for key in keys} for row in payload]
        key_sql = ",".join(f'i."{key}"' for key in keys)
        join = " AND ".join(f'p."{key}"=i."{key}"' for key in keys)
        selected = ",".join(
            f'CASE WHEN c.publication_id IS NOT NULL THEN r."{col.name}" '
            f'ELSE p."{col.name}" END AS "{col.name}"' for col in model.__table__.columns
        )
        key_columns = ",".join(f'i."{key}" AS "_key_{n}"' for n, key in enumerate(keys))
        from app.services.calculation_policy import (
            candidate_lookup_opt_enabled,
            entity_lookup_opt_enabled,
        )
        from app.services.execution_diagnostics import active_diagnostics

        diag = active_diagnostics.get()
        t_json = monotonic() if diag is not None else 0.0
        json_err = None
        try:
            params = {
                "keys": json.dumps(requested, default=_json_default, allow_nan=False),
                "publication": self.job_id,
                "table_name": name,
            }
        except BaseException as exc:
            json_err = exc
            raise
        finally:
            if diag is not None:
                diag.record_candidate_substep(
                    name, "lookup_json_encode", monotonic() - t_json,
                    rows=len(payload), error=json_err,
                )
        if candidate_lookup_opt_enabled():
            # Opt-in FACTOR-07-R2 B1: materialized ScalarArrayOpExpr (= ANY(jsonb[]))
            # probes exact candidate keys upfront, bounding cand <= batch size with zero
            # hash spill and zero non-monotonic range scan in a single roundtrip.
            params["row_keys"] = list(
                dict.fromkeys(
                    json.dumps(
                        [row[key] for key in keys],
                        default=_json_default,
                        allow_nan=False,
                    )
                    for row in requested
                )
            )
            cand_cte = """, cand AS MATERIALIZED (
              SELECT c.publication_id, c.row_key, c.is_deleted, c.row_data
              FROM public.data_publication_row c
              WHERE c.publication_id = :publication
                AND c.table_name = :table_name
                AND c.row_key = ANY(CAST(:row_keys AS jsonb[]))
            )
            """
            candidate_join = f"""LEFT JOIN cand c
              ON c.row_key = jsonb_build_array({key_sql})"""
        elif entity_lookup_opt_enabled() and "trade_date" in keys and "ts_code" in keys:
            # Precedence: candidate_lookup_opt_enabled() takes priority over entity_lookup.
            cand_cte = ""
            candidate_join = f"""LEFT JOIN LATERAL (
              SELECT c.publication_id, c.is_deleted, c.row_data
              FROM public.data_publication_row c
              WHERE c.publication_id = :publication
                AND c.table_name = :table_name
                AND c.trade_date = i.trade_date
                AND c.entity_key = i.ts_code
                AND c.row_key = jsonb_build_array({key_sql})
              UNION ALL
              SELECT c.publication_id, c.is_deleted, c.row_data
              FROM public.data_publication_row c
              WHERE c.publication_id = :publication
                AND c.table_name = :table_name
                AND c.trade_date = i.trade_date
                AND c.entity_key IS NULL
                AND c.row_key = jsonb_build_array({key_sql})
                AND EXISTS (
                  SELECT 1 FROM public.data_publication_row _nl
                  WHERE _nl.publication_id = :publication
                    AND _nl.table_name = :table_name
                    AND _nl.entity_key IS NULL
                )
              OFFSET 0
            ) c ON true"""
        else:
            cand_cte = ""
            candidate_join = f"""LEFT JOIN public.data_publication_row c
              ON c.publication_id = :publication
              AND c.table_name = :table_name
              AND c.row_key = jsonb_build_array({key_sql})"""
        # Public OFFSET 0 retains its parameterized natural-key probe.
        statement = text(f"""WITH input_keys AS (
            SELECT * FROM jsonb_populate_recordset(NULL::public."{name}",CAST(:keys AS jsonb)))
            {cand_cte}SELECT {key_columns},{selected},
              CASE WHEN c.publication_id IS NOT NULL THEN NOT c.is_deleted
                ELSE p."{keys[0]}" IS NOT NULL END AS _has_current,
              to_jsonb(p) AS _publication_base,now() AS _transaction_now
            FROM input_keys i
            {candidate_join}
            LEFT JOIN LATERAL (SELECT * FROM public."{name}" p
              WHERE {join} OFFSET 0) p ON true
            CROSS JOIN LATERAL jsonb_populate_record(NULL::public."{name}",c.row_data) r""")
        existing, bases, now = {}, {}, None
        t_exec = monotonic() if diag is not None else 0.0
        exec_err = None
        try:
            for row in self.db.execute(statement, params).mappings():
                key = tuple(row[f"_key_{n}"] for n in range(len(keys)))
                if row["_has_current"]:
                    existing[key] = {col.name: row[col.name] for col in model.__table__.columns}
                if row["_publication_base"] is not None:
                    bases[key] = {"_publication_base": row["_publication_base"]}
                now = row["_transaction_now"]
        except BaseException as exc:
            exec_err = exc
            raise
        finally:
            if diag is not None:
                diag.record_candidate_substep(
                    name, "lookup_db_execute", monotonic() - t_exec,
                    rows=len(payload), error=exec_err,
                )
        return existing, bases, now

    def upsert(
        self,
        model,
        payload,
        conflict_columns,
        update_columns=None,
        preserve_existing_on_null_columns=None,
        merge_json_columns=None,
    ):
        name = model.__tablename__
        if tuple(conflict_columns) != KEYS[name]:
            raise ValueError("PUBLICATION_CONFLICT_KEY_MISMATCH")
        source = self.db.info["calculation_job_id"]
        self.register_source(source, invalidate=name in CORE)
        count = 0
        progress = ProgressStep(name, "candidate", total_rows=len(payload),
                                batch_count=(len(payload) + 499) // 500)
        # Bound key lookups and JSON inserts; never load all historical A rows.
        from app.services.execution_diagnostics import active_diagnostics

        diag = active_diagnostics.get()
        for offset in range(0, len(payload), 500):
            batch = payload[offset : offset + 500]
            index = offset // 500 + 1
            batch_started = monotonic()
            progress.report("lookup_candidate", completed_rows=count, batch_index=index,
                            log=index==1)
            existing, bases, now = self._lookup_batch(model, batch)
            progress.report("lookup_published", completed_rows=count, batch_index=index)
            progress.report("prepare", completed_rows=count, batch_index=index)
            t_id = monotonic() if diag is not None else 0.0
            id_err = None
            new_ids = iter(())
            try:
                if "id" in model.__table__.c:
                    missing = sum(
                        tuple(row[k] for k in KEYS[name]) not in existing for row in batch
                    )
                    if missing:
                        new_ids = iter(
                            self.db.scalars(
                                text(
                                    "SELECT nextval(pg_get_serial_sequence(:table_name, 'id')) "
                                    "FROM generate_series(1, :amount)"
                                ),
                                {"table_name": f"public.{name}", "amount": missing},
                            )
                        )
            except BaseException as exc:
                id_err = exc
                raise
            finally:
                if diag is not None:
                    diag.record_candidate_substep(
                        name, "id_alloc", monotonic() - t_id, rows=len(batch), error=id_err,
                    )
            t_prep = monotonic() if diag is not None else 0.0
            prep_err = None
            staged = []
            try:
                updates = (
                    update_columns
                    if update_columns is not None
                    else [
                        c.name
                        for c in model.__table__.columns
                        if not c.primary_key and c.name not in conflict_columns
                    ]
                )
                for row in batch:
                    key = tuple(row[k] for k in KEYS[name])
                    previous = existing.get(key, {})
                    prepared = {}
                    for col in model.__table__.columns:
                        if col.name in row:
                            value = row[col.name]
                        elif col.name == "id":
                            value = previous.get("id") if previous else next(new_ids)
                        elif col.default is not None and col.default.is_scalar:
                            value = col.default.arg
                        elif col.server_default is not None:
                            value = now
                        else:
                            value = None
                        # Existing INSERTs accept integral floating counters from
                        # pandas. JSON record input uses integer text syntax, so
                        # preserve the value with its actual column type (0.0→0),
                        # never round/truncate non-integral business values.
                        if (
                            isinstance(col.type, Integer)
                            and type(value) is float
                            and value.is_integer()
                        ):
                            value = int(value)
                        prepared[col.name] = value
                    if previous:
                        final = dict(previous)
                        for col in updates:
                            value = prepared[col]
                            if col in (preserve_existing_on_null_columns or ()) and value is None:
                                value = previous.get(col)
                            if (
                                col in (merge_json_columns or ())
                                and previous.get(col) is not None
                            ):
                                value = {**previous[col], **(value or {})}
                            final[col] = value
                    else:
                        final = prepared
                    provenance = final.get("calc_run_id") or final.get("job_id") or source
                    if UUID(str(provenance)) != source:
                        raise ValueError("PUBLICATION_SOURCE_MISMATCH")
                    staged.append(
                        dict(
                            publication_id=self.job_id,
                            table_name=name,
                            row_key=key,
                            row_data=final,
                            base_row=(bases[key]["_publication_base"] if key in bases else None),
                            source_id=source,
                            is_deleted=False,
                            trade_date=final.get("trade_date"),
                            entity_key=final.get("ts_code"),
                        )
                    )
            except BaseException as exc:
                prep_err = exc
                raise
            finally:
                if diag is not None:
                    diag.record_candidate_substep(
                        name, "python_prepare", monotonic() - t_prep,
                        rows=len(batch), error=prep_err,
                    )
            progress.report("store", completed_rows=count, batch_index=index)
            self._store(staged)
            count += len(batch)
            self._maybe_analyze_trade_status_candidates(
                table_name=name,
                source_id=source,
                batch_rows=len(batch),
                has_remaining_batches=(offset + len(batch)) < len(payload),
            )
            progress.report("batch_complete", completed_rows=count, batch_index=index,
                            advanced=True, log=(monotonic()-batch_started>=30))
        progress.report("complete", completed_rows=count, batch_index=progress.batch_count,
                        advanced=True, log=True)
        return count

    def _maybe_analyze_trade_status_candidates(
        self,
        *,
        table_name: str,
        source_id: UUID,
        batch_rows: int,
        has_remaining_batches: bool,
    ) -> str | None:
        """Opt-in B1-A: single bounded in-tx ANALYZE for root recalculate trade_status."""
        if (
            table_name != CANDIDATE_ANALYZE_TARGET_TABLE
            or not self.ready
            or self._job_type != "recalculate"
            or self._parent_job_id is not None
            or source_id != self.job_id
            or self._trade_status_analyze_attempted
        ):
            return None
        self._trade_status_rows_stored += int(batch_rows)
        if (
            self._trade_status_rows_stored < CANDIDATE_ANALYZE_ROW_THRESHOLD
            or not has_remaining_batches
        ):
            return None
        execution = current_execution.get()
        if (
            execution is None
            or execution.job_id != self.job_id
            or execution.token != self.token
        ):
            return None
        from app.services.calculation_policy import candidate_analyze_opt_enabled

        if not candidate_analyze_opt_enabled():
            return None

        conn = self.db.connection()
        if getattr(getattr(conn, "dialect", None), "name", None) != "postgresql":
            return None

        self._trade_status_analyze_attempted = True
        checkpoint()

        from app.services.execution_diagnostics import active_diagnostics

        diag = active_diagnostics.get()
        started = monotonic()

        def _safe_sqlstate(exc):
            code = getattr(getattr(exc, "orig", None), "sqlstate", None)
            return code if isinstance(code, str) and len(code) == 5 and code.isalnum() else None

        def _emit_analyze_diag(ev_outcome, *, sqlstate=None, exc=None):
            if diag is None:
                return
            try:
                elapsed = monotonic() - started
                diag.record_candidate_analyze(
                    table_name,
                    rows=self._trade_status_rows_stored,
                    seconds=elapsed,
                    outcome=ev_outcome,
                    sqlstate=sqlstate,
                )
                # Skipped timeouts are neither successful refreshes nor business failures.
                if ev_outcome == "ok":
                    diag.record(
                        table_name,
                        "candidate_analyze",
                        elapsed,
                        rows=self._trade_status_rows_stored,
                    )
                elif ev_outcome == "error":
                    diag.record(
                        table_name,
                        "candidate_analyze",
                        elapsed,
                        rows=self._trade_status_rows_stored,
                        error=exc,
                    )
            except Exception:
                pass  # Diagnostics must never mask business or database errors.

        row = conn.execute(
            text("SELECT current_setting('lock_timeout'), current_setting('statement_timeout')")
        ).one()
        orig_lock_setting, orig_stmt_setting = str(row[0]), str(row[1])
        orig_lock_ms = _parse_pg_timeout_ms(orig_lock_setting)
        orig_stmt_ms = _parse_pg_timeout_ms(orig_stmt_setting)
        eff_lock_ms = (
            min(orig_lock_ms, CANDIDATE_ANALYZE_LOCK_TIMEOUT_MS)
            if orig_lock_ms > 0
            else CANDIDATE_ANALYZE_LOCK_TIMEOUT_MS
        )
        eff_stmt_ms = (
            min(orig_stmt_ms, CANDIDATE_ANALYZE_STATEMENT_TIMEOUT_MS)
            if orig_stmt_ms > 0
            else CANDIDATE_ANALYZE_STATEMENT_TIMEOUT_MS
        )

        # Use raw connection SAVEPOINT (never Session.begin_nested()) so SQLAlchemy
        # does not implicitly flush pending ORM objects or fire Session after_begin.
        conn.execute(text(f"SAVEPOINT {CANDIDATE_ANALYZE_SAVEPOINT}"))
        conn.execute(
            text(
                "SELECT set_config('lock_timeout', :lock, true), "
                "set_config('statement_timeout', :stmt, true)"
            ),
            {"lock": f"{eff_lock_ms}ms", "stmt": f"{eff_stmt_ms}ms"},
        )
        outcome = "ok"
        skip_sqlstate = None
        try:
            conn.execute(text("ANALYZE public.data_publication_row"))
        except Exception as exc:
            skip_outcome = _classify_recoverable_analyze_error(exc)
            if skip_outcome is None:
                _emit_analyze_diag("error", sqlstate=_safe_sqlstate(exc), exc=exc)
                raise
            outcome = skip_outcome
            skip_sqlstate = _safe_sqlstate(exc)
            # ROLLBACK TO SAVEPOINT reverts SET LOCAL timeouts made inside the savepoint.
            try:
                conn.execute(text(f"ROLLBACK TO SAVEPOINT {CANDIDATE_ANALYZE_SAVEPOINT}"))
                conn.execute(text(f"RELEASE SAVEPOINT {CANDIDATE_ANALYZE_SAVEPOINT}"))
            except Exception as rb_exc:
                _emit_analyze_diag("error", sqlstate=_safe_sqlstate(rb_exc), exc=rb_exc)
                raise
        else:
            # Explicit restore BEFORE RELEASE SAVEPOINT: PG retains SET LOCAL after RELEASE.
            try:
                conn.execute(
                    text(
                        "SELECT set_config('lock_timeout', :lock, true), "
                        "set_config('statement_timeout', :stmt, true)"
                    ),
                    {"lock": orig_lock_setting, "stmt": orig_stmt_setting},
                )
                conn.execute(text(f"RELEASE SAVEPOINT {CANDIDATE_ANALYZE_SAVEPOINT}"))
            except Exception as restore_exc:
                _emit_analyze_diag("error", sqlstate=_safe_sqlstate(restore_exc), exc=restore_exc)
                raise

        # Preserve attempt fact BEFORE post-analyze checkpoint() so cancel/ownership-loss
        # propagates without erasing the recorded attempt or marking the job successful.
        _emit_analyze_diag(outcome, sqlstate=skip_sqlstate)
        checkpoint()
        return outcome

    def _store(self, rows):
        if not rows:
            return
        # Deletion masks arrive in the old repository's key-sized chunks;
        # candidate rows carry more bind columns than those original keys.
        for offset in range(0, len(rows), 500):
            self._store_batch(rows[offset : offset + 500])

    @observed(
        "candidate.write")
    def _store_batch(self, rows):
        # Independent observer: cancellation/ownership must be visible even while
        # this Session holds candidate writes and FK KEY SHARE locks on the Job.
        from app.services.execution_diagnostics import active_diagnostics

        diag = active_diagnostics.get()
        t_ckpt = monotonic() if diag is not None else 0.0
        table_name = rows[0].get("table_name") if rows and isinstance(rows[0], dict) else None
        ckpt_err = None
        try:
            checkpoint()
        except BaseException as exc:
            ckpt_err = exc
            raise
        finally:
            if diag is not None and table_name is not None:
                diag.record_candidate_substep(
                    table_name, "checkpoint_cancel", monotonic() - t_ckpt,
                    rows=len(rows), error=ckpt_err,
                )
        _validate_staged_candidate_rows(rows)
        # One bounded JSON bind avoids thousands of scalar binds/SQL compilation.
        # The native composite, regular INSERT and unchanged conflict allowlist
        # retain constraints, audit triggers and first-observed base_row.
        columns = ",".join(f'"{col.name}"' for col in DataPublicationRow.__table__.columns)
        updates = ",".join(f'"{key}"=excluded."{key}"' for key in (
            "row_data", "source_id", "is_deleted", "trade_date", "entity_key",
        ))
        t_json = monotonic() if diag is not None else 0.0
        json_err = None
        try:
            encoded_rows = json.dumps(rows, default=_json_default, allow_nan=False)
        except BaseException as exc:
            json_err = exc
            raise
        finally:
            if diag is not None and table_name is not None:
                diag.record_candidate_substep(
                    table_name, "store_json_encode", monotonic() - t_json,
                    rows=len(rows), error=json_err,
                )
        t_store = monotonic() if diag is not None else 0.0
        store_err = None
        try:
            self.db.execute(
                text(f"""INSERT INTO public.data_publication_row ({columns})
                    SELECT {columns} FROM jsonb_populate_recordset(
                      NULL::public.data_publication_row,CAST(:rows AS jsonb)) r
                    ON CONFLICT (publication_id,table_name,row_key) DO UPDATE SET {updates}"""),
                {"rows": encoded_rows},
            )
        except BaseException as exc:
            store_err = exc
            raise
        finally:
            if diag is not None and table_name is not None:
                diag.record_candidate_substep(
                    table_name, "store_db_execute", monotonic() - t_store,
                    rows=len(rows), error=store_err,
                )

    def delete_keys(self, model, keys):
        from app.services.calculation_policy import entity_lookup_opt_enabled

        columns = KEYS[model.__tablename__]
        payload = [dict(zip(columns, key, strict=True)) for key in keys]
        bases = self._lookup(model, payload, public=True)
        write_entity_key = entity_lookup_opt_enabled()
        self._store(
            [
                dict(
                    publication_id=self.job_id,
                    table_name=model.__tablename__,
                    row_key=key,
                    row_data=None,
                    base_row=(bases[key]["_publication_base"] if key in bases else None),
                    source_id=self.db.info["calculation_job_id"],
                    is_deleted=True,
                    trade_date=dict(zip(columns, key, strict=True)).get("trade_date"),
                    entity_key=(
                        dict(zip(columns, key, strict=True)).get("ts_code")
                        if write_entity_key
                        else None
                    ),
                )
                for key in keys
            ]
        )

    def record_scope(self, model, filters):
        source = self.db.info["calculation_job_id"]
        self.register_source(source)
        self.db.execute(
            update(DataPublicationSource)
            .where(
                DataPublicationSource.publication_id == self.job_id,
                DataPublicationSource.source_job_id == source,
            )
            .values(validated_at=None, validation=None)
        )
        dates = []
        for expression in filters:
            for value in visitors.iterate(expression):
                if isinstance(value, BindParameter):
                    values = (
                        value.value if isinstance(value.value, (tuple, list)) else [value.value]
                    )
                    dates.extend(v for v in values if type(v) is date)
        self.db.add(
            DataPublicationScope(
                publication_id=self.job_id,
                table_name=model.__tablename__,
                source_id=source,
                start_date=min(dates) if dates else None,
                end_date=max(dates) if dates else None,
            )
        )


def record_validation(db, source_id, day, result):
    current = workspace(db)
    if current is None or source_id is None or result.has_error:
        return
    current.register_source(source_id)
    row = db.get(DataPublicationSource, (current.job_id, source_id))
    days = set((row.validation or {}).get("days", []))
    days.add(day.isoformat())
    row.validation = {**(row.validation or {}), "days": sorted(days)}
    row.validated_at = datetime.now(UTC)
    db.add(row)


def defer_dirty_resolution(db, ranges):
    current = workspace(db)
    if current is None:
        return False
    source = db.info["calculation_job_id"]
    current.register_source(source)
    row = db.get(DataPublicationSource, (current.job_id, source))
    validation = dict(row.validation or {})
    ids = set(validation.get("pending_dirty_ids", [])) | {item.id for item in ranges}
    row.validation = {**validation, "pending_dirty_ids": sorted(ids)}
    db.add(row)
    # Keep PROCESSING visible until root publication commits. In particular,
    # a successful catchup child cannot certify public A as repaired by B.
    return True


def _finish_publication_dirty(db, current, status):
    ids = {
        key
        for source in db.scalars(
            select(DataPublicationSource).where(
                DataPublicationSource.publication_id == current.job_id,
                DataPublicationSource.role == "CANDIDATE",
            )
        )
        for key in (source.validation or {}).get("pending_dirty_ids", [])
    }
    if not ids:
        return
    rows = list(
        db.scalars(
            select(m.DataDirtyRange)
            .where(m.DataDirtyRange.id.in_(ids))
            .order_by(m.DataDirtyRange.id)
            .with_for_update()
        )
    )
    if status == "SUCCESS" and (
        len(rows) != len(ids) or any(row.status != "PROCESSING" for row in rows)
    ):
        raise ValueError("PUBLICATION_DIRTY_STATE_CHANGED")
    now = datetime.now(UTC)
    for row in rows:
        if row.status != "PROCESSING":
            continue  # Existing cancellation/failure cleanup already owns it.
        row.processing_started_at = None
        if status == "SUCCESS":
            row.status, row.resolved_at, row.last_error = "RESOLVED", now, None
        elif status == "CANCELLED":
            row.status, row.resolved_at = "OPEN", None
        else:
            row.status, row.last_failed_at = "FAILED", now
            row.retry_count = int(row.retry_count or 0) + 1
            row.last_error = "PUBLICATION_NOT_COMPLETED"
        db.add(row)


def route_upsert(db, model, payload, conflict_columns, **options):
    current = workspace(db)
    if current is None or model.__tablename__ not in REGISTRY:
        return None
    if model is m.DataQualityDaily:
        # Raw diagnostics remain Provider facts and must survive failed pulls.
        from app.repositories.upsert import upsert_rows

        raw = [row for row in payload if row.get("dataset") in RAW_QUALITY]
        derived = [row for row in payload if row.get("dataset") not in RAW_QUALITY]
        if raw:
            options_copy = dict(options)
            options_copy["_published_raw_quality"] = True
            upsert_rows(db, model, raw, conflict_columns, **options_copy)
        return len(raw) + (
            current.upsert(model, derived, conflict_columns, **options) if derived else 0
        )
    return current.upsert(model, payload, conflict_columns, **options)


def _qualified_keys(model, *, public_alias="p", candidate_alias="s", dialect):
    return " AND ".join(
        f'{public_alias}."{key}" = ({candidate_alias}.row_key ->> {index})::'
        f"{model.__table__.c[key].type.compile(dialect=dialect)}"
        for index, key in enumerate(KEYS[model.__tablename__])
    )


def _validate_staged_candidate_rows(rows):
    """Fail closed before DB write if any key col in KEYS, trade_date, entity_key, or row_data
    disagrees in value, JSON type, or PostgreSQL integer range with row_key.
    """
    int_key_bounds = {
        "sector_id": (-(2**31), 2**31 - 1),
        "signal_id": (-(2**63), 2**63 - 1),
    }
    for row in rows:
        tname = row.get("table_name")
        keys = KEYS.get(tname)
        if keys is None:
            continue
        rk = row.get("row_key")
        if not isinstance(rk, (list, tuple)) or len(rk) != len(keys):
            raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
        is_deleted = bool(row.get("is_deleted"))
        rd = row.get("row_data")
        if not is_deleted and not isinstance(rd, dict):
            raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
        norm_rk = []
        for idx, col in enumerate(keys):
            kv = rk[idx]
            if col == "trade_date":
                if type(kv) is date:
                    k_norm = kv.isoformat()
                elif type(kv) is str:
                    try:
                        parsed = date.fromisoformat(kv)
                    except ValueError as exc:
                        raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}") from exc
                    if parsed.isoformat() != kv:
                        raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
                    k_norm = kv
                else:
                    raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
            elif col in int_key_bounds:
                lo, hi = int_key_bounds[col]
                if type(kv) is not int or not (lo <= kv <= hi):
                    raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
                k_norm = kv
            else:
                if type(kv) is not str or not kv:
                    raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
                k_norm = kv
            norm_rk.append(k_norm)
            if not is_deleted:
                if col not in rd:
                    raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
                rv = rd[col]
                if col == "trade_date":
                    if type(rv) is date:
                        r_norm = rv.isoformat()
                    elif type(rv) is str:
                        try:
                            parsed_r = date.fromisoformat(rv)
                        except ValueError as exc:
                            raise ValueError(
                                f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}"
                            ) from exc
                        if parsed_r.isoformat() != rv:
                            raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
                        r_norm = rv
                    else:
                        raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
                elif col in int_key_bounds:
                    lo, hi = int_key_bounds[col]
                    if type(rv) is not int or not (lo <= rv <= hi):
                        raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
                    r_norm = rv
                else:
                    if type(rv) is not str or not rv:
                        raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
                    r_norm = rv
                if type(r_norm) is not type(k_norm) or r_norm != k_norm:
                    raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
        if "trade_date" in keys:
            td_idx = keys.index("trade_date")
            rk_td = norm_rk[td_idx]
            raw_td = row.get("trade_date")
            if type(raw_td) is date:
                row_td = raw_td.isoformat()
            elif type(raw_td) is str:
                row_td = raw_td
            else:
                row_td = None
            if row_td != rk_td:
                raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
        if "ts_code" in keys:
            ts_idx = keys.index("ts_code")
            rk_ts = norm_rk[ts_idx]
            raw_ek = row.get("entity_key")
            if raw_ek is not None and type(raw_ek) is not str:
                raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
            if is_deleted:
                if raw_ek is not None and raw_ek != rk_ts:
                    raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")
            else:
                if raw_ek != rk_ts:
                    raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{tname}")


def _verify_candidate_key_invariants(db, publication_id):
    """Fail closed before publish if any candidate row has corrupted row_key/aux/payload keys
    (preserving JSON types, exact integer syntax, and PostgreSQL column ranges via CASE
    short-circuiting so dirty JSONB never triggers unclassified cast errors).
    """
    int_key_specs = {
        "sector_id": (-(2**31), 2**31 - 1, 10),
        "signal_id": (-(2**63), 2**63 - 1, 19),
    }
    for name in REGISTRY:
        keys = KEYS[name]
        checks = [
            f"(CASE WHEN jsonb_typeof(s.row_key) IS DISTINCT FROM 'array' THEN true "
            f"ELSE jsonb_array_length(s.row_key) IS DISTINCT FROM {len(keys)} END)",
            "(NOT s.is_deleted AND jsonb_typeof(s.row_data) IS DISTINCT FROM 'object')",
        ]
        for idx, col in enumerate(keys):
            if col in int_key_specs:
                lo, hi, max_digits = int_key_specs[col]
                checks.append(
                    f"(CASE "
                    f"WHEN jsonb_typeof(s.row_key->{idx}) IS DISTINCT FROM 'number' THEN true "
                    f"WHEN (s.row_key->>{idx}) !~ '^-?[0-9]+$' THEN true "
                    f"WHEN length(ltrim(s.row_key->>{idx}, '-')) > {max_digits} THEN true "
                    f"ELSE ((s.row_key->>{idx})::numeric < {lo} "
                    f"OR (s.row_key->>{idx})::numeric > {hi}) END)"
                )
                checks.append(
                    f"(NOT s.is_deleted AND ("
                    f"NOT (s.row_data ? '{col}') "
                    f"OR jsonb_typeof(s.row_data->'{col}') IS DISTINCT FROM 'number' "
                    f"OR (s.row_data->>'{col}') !~ '^-?[0-9]+$' "
                    f"OR (s.row_data->'{col}') IS DISTINCT FROM (s.row_key->{idx})))"
                )
            else:
                checks.append(
                    f"(jsonb_typeof(s.row_key->{idx}) IS DISTINCT FROM 'string' "
                    f"OR (s.row_key->>{idx}) = '')"
                )
                checks.append(
                    f"(NOT s.is_deleted AND ("
                    f"NOT (s.row_data ? '{col}') "
                    f"OR (s.row_data->'{col}') IS DISTINCT FROM (s.row_key->{idx})))"
                )
        if "trade_date" in keys:
            td_idx = keys.index("trade_date")
            checks.append("s.trade_date IS NULL")
            checks.append(f"to_jsonb(s.trade_date::text) IS DISTINCT FROM (s.row_key->{td_idx})")
        if "ts_code" in keys:
            ts_idx = keys.index("ts_code")
            checks.append(
                f"(NOT s.is_deleted AND (s.entity_key IS NULL "
                f"OR to_jsonb(s.entity_key::text) IS DISTINCT FROM (s.row_key->{ts_idx})))"
            )
            checks.append(
                f"(s.is_deleted AND s.entity_key IS NOT NULL "
                f"AND to_jsonb(s.entity_key::text) IS DISTINCT FROM (s.row_key->{ts_idx}))"
            )
        bad = db.scalar(
            text(
                "SELECT 1 FROM public.data_publication_row s "
                "WHERE s.publication_id = :pid AND s.table_name = :tname "
                "AND (" + " OR ".join(checks) + ") LIMIT 1"
            ),
            {"pid": publication_id, "tname": name},
        )
        if bad is not None:
            raise ValueError(f"PUBLICATION_CANDIDATE_KEY_MISMATCH:{name}")


def _publishable_sql(name):
    # Validated *requested* dates only: warm-up calculations stay private.
    return (
        "s.publication_id = :root AND s.table_name = '" + name + "' AND EXISTS ("
        "SELECT 1 FROM public.data_publication_source v WHERE v.publication_id = :root "
        "AND v.source_job_id = s.source_id AND v.role = 'CANDIDATE' "
        "AND v.validated_at IS NOT NULL AND (v.validation->'days') ? s.trade_date::text)"
    )


def _verify_candidate(db, current):
    scopes = list(
        db.scalars(
            select(DataPublicationScope).where(
                DataPublicationScope.publication_id == current.job_id
            )
        )
    )
    sources = list(
        db.scalars(
            select(DataPublicationSource).where(
                DataPublicationSource.publication_id == current.job_id,
                DataPublicationSource.role == "CANDIDATE",
            )
        )
    )
    by_source = {row.source_job_id: row for row in sources}
    verified_sources = set()
    for source_id in {scope.source_id for scope in scopes}:
        source = by_source.get(source_id)
        job = db.get(JobRun, source_id)
        if source_id == current.job_id and job is not None and job.job_type == "catchup":
            # Raw refresh prepares trade-status rows for internal use. Only a
            # full recalculation child may validate/publish them, never the
            # catchup parent's partial preparatory scope.
            continue
        if source is None or source.validated_at is None or job is None:
            raise ValueError("PUBLICATION_QUALITY_NOT_VALIDATED")
        if source_id != current.job_id and job.status != "SUCCESS":
            raise ValueError("PUBLICATION_CHILD_NOT_SUCCESSFUL")
        verified_sources.add(source_id)
        days = {date.fromisoformat(day) for day in source.validation["days"]}
        metadata = dict(job.job_metadata or {})
        start = metadata.get("start") or metadata.get("trade_date")
        end = metadata.get("end") or metadata.get("trade_date")
        if start is None and job.target_trade_date:
            start = end = job.target_trade_date.isoformat()
        if start is None or end is None:
            raise ValueError("PUBLICATION_RANGE_NOT_PROVEN")
        expected = set(
            db.scalars(
                select(m.TradeCalendar.cal_date).where(
                    m.TradeCalendar.is_open.is_(True),
                    m.TradeCalendar.cal_date.between(
                        date.fromisoformat(start), date.fromisoformat(end)
                    ),
                )
            )
        )
        if not expected or days != expected:
            raise ValueError("PUBLICATION_VALIDATED_DATES_MISMATCH")
        for name in CORE:
            covered = {
                day
                for scope in scopes
                if scope.source_id == source_id
                and scope.table_name == name
                and scope.start_date
                and scope.end_date
                for day in days
                if scope.start_date <= day <= scope.end_date
            }
            if covered != days:
                raise ValueError(f"PUBLICATION_STAGE_INCOMPLETE:{name}")
        from app.core.config import get_settings
        from app.services.quality.opportunity_quality import check_opportunity_quality

        settings = get_settings()
        identity = data_queue_identity()
        for day in sorted(days):
            checkpoint()
            quality = check_opportunity_quality(
                db,
                day,
                strategy_hash=identity["analysis"],
                opportunity_hash=identity["opportunity"],
                algo_version=settings.algo_version,
                config=settings.opportunity_config,
            )
            if not quality.is_complete:
                raise ValueError("PUBLICATION_OPPORTUNITY_QUALITY_FAILED")
    if not scopes:
        raise ValueError("PUBLICATION_SCOPE_MISSING")
    _verify_candidate_key_invariants(db, current.job_id)
    from app.services.analysis_identity import (
        FACTOR_CALC_VERSION,
        MARKET_CALC_VERSION,
        OPPORTUNITY_CALC_VERSION,
        SECTOR_CALC_VERSION,
        SIGNAL_CALC_VERSION,
        THEME_CALC_VERSION,
        TRADE_STATUS_CALC_VERSION,
        TREND_CALC_VERSION,
    )

    versions = dict(
        zip(
            (model.__tablename__ for model in MODELS[:8]),
            (
                TRADE_STATUS_CALC_VERSION,
                FACTOR_CALC_VERSION,
                MARKET_CALC_VERSION,
                SECTOR_CALC_VERSION,
                THEME_CALC_VERSION,
                TREND_CALC_VERSION,
                OPPORTUNITY_CALC_VERSION,
                SIGNAL_CALC_VERSION,
            ),
            strict=True,
        )
    )
    identity = data_queue_identity()
    for name, version in versions.items():
        expected_hash = (
            identity["opportunity"]
            if name in {"theme_factor_daily", "stock_opportunity_daily"}
            else identity["analysis"]
        )
        count = db.scalar(
            select(func.count())
            .select_from(DataPublicationRow)
            .where(
                DataPublicationRow.publication_id == current.job_id,
                DataPublicationRow.table_name == name,
                DataPublicationRow.is_deleted.is_(False),
                DataPublicationRow.source_id.in_(verified_sources),
                (DataPublicationRow.row_data["calc_version"].as_string().is_distinct_from(version))
                | (
                    DataPublicationRow.row_data["config_hash"]
                    .as_string()
                    .is_distinct_from(expected_hash)
                )
                | (
                    DataPublicationRow.row_data["calc_run_id"]
                    .as_string()
                    .is_distinct_from(DataPublicationRow.source_id.cast(String))
                ),
            )
        )
        if count:
            raise ValueError(f"PUBLICATION_CANDIDATE_IDENTITY_MISMATCH:{name}")
        model = REGISTRY[name]
        extra_identity = []
        if "source_strategy_config_hash" in model.__table__.c:
            extra_identity.append(
                DataPublicationRow.row_data["source_strategy_config_hash"]
                .as_string()
                .is_distinct_from(identity["analysis"])
            )
        if "algo_version" in model.__table__.c:
            from app.core.config import get_settings

            extra_identity.append(
                DataPublicationRow.row_data["algo_version"]
                .as_string()
                .is_distinct_from(get_settings().algo_version)
            )
        for mismatch in extra_identity:
            if db.scalar(
                select(DataPublicationRow.publication_id)
                .where(
                    DataPublicationRow.publication_id == current.job_id,
                    DataPublicationRow.table_name == name,
                    DataPublicationRow.is_deleted.is_(False),
                    DataPublicationRow.source_id.in_(verified_sources),
                    mismatch,
                )
                .limit(1)
            ):
                raise ValueError(f"PUBLICATION_CANDIDATE_IDENTITY_MISMATCH:{name}")


@observed("publish.prepare")
def finish_publication(db, job, status):
    """Called inside the Job terminal CAS transaction; never commits itself."""
    current = workspace(db)
    if current is None or not current.ready:
        return None
    if job.id != current.job_id:
        return {"state": "PREPARING", "identity": str(current.job_id), "parent_owned": True}
    from app.services.execution_diagnostics import active_diagnostics

    diag = active_diagnostics.get()
    job_id_str = str(current.job_id)

    def _set_pub_ctx(op_name, table_name=None, rem_before=None, sqlstate=None):
        db.info["publication_failure_context"] = {
            "job_id": job_id_str,
            "entered_publication": True,
            "operation": op_name,
            "table_name": table_name,
            "remaining_budget_ms_before": rem_before,
            "sqlstate": sqlstate,
            "publication_result": "ABORTED",
        }

    def _safe_rowcount(res):
        rc = getattr(res, "rowcount", None)
        return rc if isinstance(rc, int) and rc >= 0 else None

    if status == "SUCCESS":
        _set_pub_ctx("ledger_read")
    ledger = db.get(DataPublication, current.job_id)
    if ledger is None or ledger.execution_token != current.token or ledger.state != "PREPARING":
        raise JobOwnershipLost("PUBLICATION_OWNERSHIP_LOST")
    if status != "SUCCESS":
        _finish_publication_dirty(db, current, status)
        ledger.state = "ABORTED"
        db.add(ledger)
        return {"state": "ABORTED", "identity": str(current.job_id)}

    _set_pub_ctx("entry_candidate_check")
    count = db.scalar(
        select(func.count())
        .select_from(DataPublicationRow)
        .where(DataPublicationRow.publication_id == current.job_id)
    )
    if not count and not db.scalar(
        select(DataPublicationScope.id)
        .where(DataPublicationScope.publication_id == current.job_id)
        .limit(1)
    ):
        db.info.pop("publication_failure_context", None)
        ledger.state = "ABORTED"
        db.add(ledger)
        return {"state": "NO_CHANGES", "identity": str(current.job_id)}
    checkpoint()
    _set_pub_ctx("verify_candidate")
    progress = ProgressStep("publication.verify", "validate")
    progress.report("query", log=True)
    t_verify = _diag_monotonic() if diag is not None else 0.0
    try:
        if getattr(current, "ab_public_read_evidence", None):
            from app.repositories.ab_merge_read import verify_public_read_evidence

            db.execute(text("LOCK TABLE public.stock_trade_status_daily IN SHARE MODE"))
            verify_public_read_evidence(db, current)
        _verify_candidate(db, current)
    except BaseException as exc:
        code = getattr(getattr(exc, "orig", None), "sqlstate", None)
        safe_code = code if isinstance(code, str) and len(code) == 5 and code.isalnum() else None
        db.info["publication_failure_context"]["sqlstate"] = safe_code
        if diag is not None:
            diag.record_publication_statement(
                operation="verify_candidate",
                table_name=None,
                remaining_budget_ms_before=None,
                elapsed_ms=(_diag_monotonic() - t_verify) * 1000.0,
                row_count=None,
                outcome="error",
                sqlstate=safe_code,
            )
        raise
    if diag is not None:
        diag.record_publication_statement(
            operation="verify_candidate",
            table_name=None,
            remaining_budget_ms_before=None,
            elapsed_ms=(_diag_monotonic() - t_verify) * 1000.0,
            row_count=None,
            outcome="ok",
            sqlstate=None,
        )
    progress.report("complete", advanced=True, log=True)
    _set_pub_ctx("owner_lock_verify")
    owner = db.scalar(
        select(JobRun)
        .where(JobRun.id == current.job_id)
        .with_for_update(key_share=True)
        .execution_options(populate_existing=True)
    )
    if owner.execution_token != current.token or owner.status != "RUNNING":
        raise JobOwnershipLost("PUBLICATION_OWNERSHIP_LOST")
    if owner.cancel_requested:
        raise JobCancelled("JOB_CANCEL_REQUESTED")
    if ledger.identity != data_queue_identity():
        raise ValueError("JOB_CONFIG_CHANGED")
    _set_pub_ctx("ledger_flush")
    ledger.publish_started_at = datetime.now(UTC)
    db.flush()
    started = monotonic()
    deadline_ms = int(scheduler_setting("data_publish_timeout_ms", 300000))

    def budget():
        remaining = deadline_ms - int((monotonic() - started) * 1000)
        if "publication_failure_context" in db.info:
            db.info["publication_failure_context"]["remaining_budget_ms_before"] = remaining
        if remaining <= 0:
            raise ValueError("PUBLICATION_TIME_BUDGET_EXCEEDED")
        db.execute(
            text("SELECT set_config('statement_timeout', :value, true)"), {"value": str(remaining)}
        )
        return remaining

    def run_pub_op(op_name, table_name, fn, *, use_budget=True, row_count_fn=None):
        rem_before = None
        _set_pub_ctx(op_name, table_name, rem_before)
        op_started = _diag_monotonic() if diag is not None else 0.0
        try:
            if use_budget:
                rem_before = budget()
            res = fn()
        except BaseException as exc:
            code = getattr(getattr(exc, "orig", None), "sqlstate", None)
            safe_code = (
                code if isinstance(code, str) and len(code) == 5 and code.isalnum() else None
            )
            ctx = db.info.get("publication_failure_context")
            if isinstance(ctx, dict):
                ctx["sqlstate"] = safe_code
                if rem_before is None:
                    rem_before = ctx.get("remaining_budget_ms_before")
            if diag is not None:
                diag.record_publication_statement(
                    operation=op_name,
                    table_name=table_name,
                    remaining_budget_ms_before=rem_before,
                    elapsed_ms=(_diag_monotonic() - op_started) * 1000.0,
                    row_count=None,
                    outcome="error",
                    sqlstate=safe_code,
                )
            raise
        if diag is not None:
            cnt = row_count_fn(res) if row_count_fn is not None else None
            diag.record_publication_statement(
                operation=op_name,
                table_name=table_name,
                remaining_budget_ms_before=rem_before,
                elapsed_ms=(_diag_monotonic() - op_started) * 1000.0,
                row_count=cnt,
                outcome="ok",
                sqlstate=None,
            )
        return res

    from app.services.calculation_policy import active_policy

    policy = active_policy.get()
    if policy is not None:
        run_pub_op("source_verify", None, policy.verify_source)
    for input_window in getattr(current, "factor_input_windows", []):
        run_pub_op(
            "input_window_verify",
            None,
            lambda iw=input_window: iw.verify(publish_budget=budget),
            use_budget=False,
        )

    parameters = {"root": current.job_id}
    counts = {}
    total = 0
    progress = ProgressStep("publication.count", "validate", batch_count=len(REGISTRY))
    for name in REGISTRY:
        progress.report("query", batch_index=len(counts) + 1, log=True)
        amount = run_pub_op(
            "count",
            name,
            lambda n=name: db.scalar(
                text(
                    "SELECT count(*) FROM public.data_publication_row s WHERE "
                    + _publishable_sql(n)
                ),
                parameters,
            ),
            row_count_fn=lambda r: int(r) if isinstance(r, int) and r >= 0 else None,
        )
        counts[name] = amount
        total += amount
    if not total:
        db.info.pop("publication_failure_context", None)
        ledger.state = "ABORTED"
        db.add(ledger)
        return {"state": "NO_CHANGES", "identity": str(current.job_id)}
    _set_pub_ctx("row_budget_check", None, None)
    if total > int(scheduler_setting("data_publish_max_rows", 10000000)):
        raise ValueError("PUBLICATION_ROW_BUDGET_EXCEEDED")
    progress = ProgressStep("publication.tables", "publish", total_rows=total,
                            batch_count=len(REGISTRY))
    processed = 0
    for index, (name, model) in enumerate(REGISTRY.items(), start=1):
        progress.name = f"publication.{name}"
        progress.report("lookup_published", completed_rows=processed,
                        batch_index=index, log=True)
        predicate = _publishable_sql(name)
        join = _qualified_keys(model, dialect=db.get_bind().dialect)
        # Verify the published preimage has not changed behind the serial lane
        # (e.g. an unsupported legacy direct CLI or manual administrator write).
        changed = run_pub_op(
            "base_compare",
            name,
            lambda n=name, j=join, p=predicate: db.scalar(
                text(f"""SELECT EXISTS(SELECT 1
                FROM public.data_publication_row s LEFT JOIN public."{n}" p ON {j}
                WHERE {p} AND to_jsonb(p) IS DISTINCT FROM s.base_row)"""),
                parameters,
            ),
        )
        if changed:
            raise ValueError("PUBLICATION_BASE_CHANGED")
        keys = ",".join(f'p."{key}"' for key in KEYS[name])
        run_pub_op(
            "preimage_insert",
            name,
            lambda n=name, k=keys, j=join, p=predicate: db.execute(
                text(f"""INSERT INTO public.data_publication_preimage
                (publication_id, table_name, row_key, row_data)
                SELECT :root, '{n}', jsonb_build_array({k}), to_jsonb(p)
                FROM public."{n}" p JOIN public.data_publication_row s ON {j}
                WHERE {p} ON CONFLICT DO NOTHING"""),
                parameters,
            ),
            row_count_fn=_safe_rowcount,
        )
        if name == "strategy_signal":
            # Preserve evaluation evidence before the existing signal FK's
            # ON DELETE CASCADE runs at publication, never at a checkpoint.
            run_pub_op(
                "signal_eval_cascade_preimage",
                name,
                lambda j=join, p=predicate: db.execute(
                    text(f"""INSERT INTO public.data_publication_preimage
                    (publication_id, table_name, row_key, row_data)
                    SELECT :root, 'signal_forward_eval',
                      jsonb_build_array(e.signal_id,e.eval_version,e.entry_basis), to_jsonb(e)
                    FROM public.signal_forward_eval e
                    JOIN public.strategy_signal p ON e.signal_id=p.id
                    JOIN public.data_publication_row s ON {j}
                    WHERE {p} AND s.is_deleted ON CONFLICT DO NOTHING"""),
                    parameters,
                ),
                row_count_fn=_safe_rowcount,
            )
        run_pub_op(
            "tombstone_delete",
            name,
            lambda n=name, j=join, p=predicate: db.execute(
                text(
                    f'DELETE FROM public."{n}" p USING public.data_publication_row s '
                    f"WHERE {p} AND s.is_deleted AND {j}"
                ),
                parameters,
            ),
            row_count_fn=_safe_rowcount,
        )
        columns = [col.name for col in model.__table__.columns]
        quoted = ",".join(f'"{col}"' for col in columns)
        updates = ",".join(
            f'"{col}"=EXCLUDED."{col}"'
            for col in columns
            if col not in {c.name for c in model.__table__.primary_key}
        )
        conflict = ",".join(f'"{col}"' for col in KEYS[name])
        progress.report("store", completed_rows=processed,
                        batch_index=index, log=True)
        run_pub_op(
            "publish_upsert",
            name,
            lambda n=name, q=quoted, cols=columns, p=predicate, c=conflict, u=updates: db.execute(
                text(f"""INSERT INTO public."{n}" ({q})
                SELECT {",".join(f'r."{col}"' for col in cols)}
                FROM public.data_publication_row s CROSS JOIN LATERAL
                jsonb_populate_record(NULL::public."{n}", s.row_data) r
                WHERE {p} AND NOT s.is_deleted
                ON CONFLICT ({c}) DO UPDATE SET {u}"""),
                parameters,
            ),
            row_count_fn=_safe_rowcount,
        )
        processed += counts[name]
        progress.report("batch_complete", completed_rows=processed,
                        batch_index=index, advanced=True, log=True)
    # Retain real previous Job references without fabricating missing legacy jobs.
    run_pub_op(
        "preimage_source_ref",
        None,
        lambda: db.execute(
            text("""INSERT INTO public.data_publication_source
            (publication_id, source_job_id, role)
            SELECT DISTINCT :root, j.id, 'PREIMAGE' FROM public.data_publication_preimage p
            JOIN public.job_run j ON j.id = COALESCE(p.row_data->>'calc_run_id',
                                                   p.row_data->>'job_id')::uuid
            WHERE p.publication_id = :root ON CONFLICT DO NOTHING"""),
            parameters,
        ),
        row_count_fn=lambda r: max(0, int(getattr(r, "rowcount", 0) or 0)),
    )
    run_pub_op(
        "dirty_finish",
        None,
        lambda: _finish_publication_dirty(db, current, "SUCCESS"),
        use_budget=False,
    )
    run_pub_op("final_budget_check", None, lambda: None, use_budget=True)
    db.info.pop("publication_failure_context", None)
    ledger.state = "PUBLISHED"
    ledger.published_at = datetime.now(UTC)
    ledger.row_counts = counts
    db.add(ledger)
    progress.name = "publication.tables"
    progress.report("complete", completed_rows=processed, batch_index=len(REGISTRY),
                    advanced=True, log=True)
    return {
        "state": "PUBLISHED",
        "identity": str(current.job_id),
        "published_at": ledger.published_at.isoformat(),
        "row_counts": counts,
    }
