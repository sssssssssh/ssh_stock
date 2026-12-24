"""Frozen historical PublicationWorkspace.upsert reference from commit bf7b6a3.

Provenance:
- Commit: bf7b6a35a453c7d82be363dec2e0f5157221db92
- Path:   backend/app/services/data_publication.py (lines 279-389)
- Blob:   fcad174573ce76d957a9ad239f85b9a990d30fa0
- AST SHA256: 083180e575856afe00b876f674e8b3cb352b1817dc5d37230eb21a8644e7e000

Used strictly as an offline historical comparison fixture so tests never mutate
or reverse-engineer the current production method AST.
"""

import ast
import hashlib

FROZEN_COMMIT = "bf7b6a35a453c7d82be363dec2e0f5157221db92"
FROZEN_BLOB = "fcad174573ce76d957a9ad239f85b9a990d30fa0"
FROZEN_AST_SHA256 = "083180e575856afe00b876f674e8b3cb352b1817dc5d37230eb21a8644e7e000"

FROZEN_UPSERT_SOURCE = '''\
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
    for offset in range(0, len(payload), 500):
        batch = payload[offset : offset + 500]
        index = offset // 500 + 1
        batch_started = monotonic()
        progress.report("lookup_candidate", completed_rows=count, batch_index=index,
                        log=index==1)
        existing, bases, now = self._lookup_batch(model, batch)
        progress.report("lookup_published", completed_rows=count, batch_index=index)
        progress.report("prepare", completed_rows=count, batch_index=index)
        new_ids = iter(())
        if "id" in model.__table__.c:
            missing = sum(tuple(row[k] for k in KEYS[name]) not in existing for row in batch)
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
        staged = []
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
            updates = (
                update_columns
                if update_columns is not None
                else [
                    c.name
                    for c in model.__table__.columns
                    if not c.primary_key and c.name not in conflict_columns
                ]
            )
            if previous:
                final = dict(previous)
                for col in updates:
                    value = prepared[col]
                    if col in (preserve_existing_on_null_columns or ()) and value is None:
                        value = previous.get(col)
                    if col in (merge_json_columns or ()) and previous.get(col) is not None:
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
                    row_key=_json(key),
                    row_data=_json(final),
                    base_row=(bases[key]["_publication_base"] if key in bases else None),
                    source_id=source,
                    is_deleted=False,
                    trade_date=final.get("trade_date"),
                    entity_key=final.get("ts_code"),
                )
            )
        progress.report("store", completed_rows=count, batch_index=index)
        self._store(staged)
        count += len(batch)
        progress.report("batch_complete", completed_rows=count, batch_index=index,
                        advanced=True, log=(monotonic()-batch_started>=30))
    progress.report("complete", completed_rows=count, batch_index=progress.batch_count,
                    advanced=True, log=True)
    return count
'''


def load_frozen_bf7b6a3_upsert_ast() -> ast.FunctionDef:
    """Parse and verify the frozen bf7b6a3 PublicationWorkspace.upsert AST."""
    tree = ast.parse(FROZEN_UPSERT_SOURCE)
    method = tree.body[0]
    assert isinstance(method, ast.FunctionDef) and method.name == "upsert"
    digest = hashlib.sha256(ast.dump(method).encode()).hexdigest()
    assert digest == FROZEN_AST_SHA256, f"FROZEN_UPSERT_AST_DRIFT: {digest}"
    return method
