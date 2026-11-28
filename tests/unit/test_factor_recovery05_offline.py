"""Bounded CPU/SQL-construction diagnostic; no SQL execution or Worker service.

Publication methods are source-isolated (telemetry decorators excluded). The
factor engine is loaded intact from its actual file, without the service package.
Neither is a substitute for native service/PG acceptance.
"""

import ast
import copy
import hashlib
import importlib.util
import json
import sys
import unittest
from collections import Counter
from datetime import UTC, date, datetime
from pathlib import Path
from time import monotonic, perf_counter
from types import SimpleNamespace
from uuid import UUID

import pandas as pd
from app.models.data_publication import DataPublicationRow, DataPublicationSource
from app.models.job import JobRun
from app.models.market_data import StockFactorDaily
from app.services.job_execution import JobCancelled, JobOwnershipLost
from sqlalchemy import Integer, text
from sqlalchemy.dialects.postgresql import dialect, insert
from sqlalchemy.orm import Session

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "backend/app/services/data_publication.py"
IDENTITY = UUID("00000000-0000-0000-0000-000000000005")
NOW = datetime(2026, 1, 1, tzinfo=UTC)
EVIDENCE = []


class Progress:
    def __init__(self, *args, batch_count, **kwargs):
        self.batch_count = batch_count

    def report(self, *args, **kwargs):
        pass


def workspace_type(previous=False):
    tree = ast.parse(SOURCE.read_bytes())
    cls = copy.deepcopy(next(n for n in tree.body if isinstance(n, ast.ClassDef)
                             and n.name == "PublicationWorkspace"))
    names = {"register_source", "_lookup_batch", "upsert", "_store", "_store_batch"}
    cls.body = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert len(cls.body) == 5
    for method in cls.body:
        method.decorator_list = []  # Exclude telemetry, not business instructions.
        if previous and method.name == "upsert":
            # Undo only the later direct-JSON staging for the frozen reference.
            for node in ast.walk(method):
                if isinstance(node, ast.keyword) and node.arg in {"row_key", "row_data"}:
                    assert isinstance(node.value, ast.Name)
                    assert node.value.id == {"row_key": "key", "row_data": "final"}[node.arg]
                    node.value = ast.Call(func=ast.Name(id="_json", ctx=ast.Load()),
                                          args=[node.value], keywords=[])
            batch = next(n for n in method.body if isinstance(n, ast.For))
            rows = next(n for n in batch.body if isinstance(n, ast.For))
            assignment = next(n for n in batch.body if isinstance(n, ast.Assign)
                              and any(isinstance(t, ast.Name) and t.id == "updates"
                                      for t in n.targets))
            batch.body.remove(assignment)
            boundary = next(n for n in rows.body if isinstance(n, ast.If)
                            and isinstance(n.test, ast.Name) and n.test.id == "previous")
            rows.body.insert(rows.body.index(boundary), assignment)
            assert hashlib.sha256(ast.dump(method).encode()).hexdigest() == (
                "083180e575856afe00b876f674e8b3cb352b1817dc5d37230eb21a8644e7e000")
    helpers = [n for n in tree.body if isinstance(n, ast.FunctionDef)
               and n.name in {"_json", "_json_default"}]
    assert {n.name for n in helpers} == {"_json", "_json_default"}

    def checkpoint():
        pass

    namespace = dict(json=json, date=date, datetime=datetime, UUID=UUID, Integer=Integer,
                     monotonic=monotonic, ProgressStep=Progress, checkpoint=checkpoint,
                     insert=insert, text=text, JobRun=JobRun,
                     JobOwnershipLost=JobOwnershipLost, DataPublicationRow=DataPublicationRow,
                     DataPublicationSource=DataPublicationSource, CORE={"stock_factor_daily"},
                     REGISTRY={"stock_factor_daily": StockFactorDaily},
                     KEYS={"stock_factor_daily": ("trade_date", "ts_code")})
    module = ast.Module(body=[*helpers, cls], type_ignores=[])
    exec(compile(ast.fix_missing_locations(module), str(SOURCE), "exec"), namespace)
    return namespace["PublicationWorkspace"], namespace


class RecordingSession(Session):
    """Compile real statements; emulate only a bounded candidate/public fixture."""

    def __init__(self):
        super().__init__(autoflush=False)
        self.info["calculation_job_id"] = IDENTITY
        self.public, self.candidates = {}, {}
        self.calls = []
        self.compile_seconds = self.fake_io_seconds = 0.0
        self.owner = SimpleNamespace(id=IDENTITY, parent_job_id=None)
        self.owner_gets = 0

    def get(self, model, identity, **kwargs):
        assert model is JobRun and identity == IDENTITY
        self.owner_gets += 1
        return self.owner

    def commit(self):
        raise AssertionError("NO_COMMIT")

    def flush(self, *args, **kwargs):
        raise AssertionError("NO_FLUSH")

    def execute(self, statement, params=None, **kwargs):
        started = perf_counter()
        sql = str(statement.compile(dialect=dialect()))
        self.compile_seconds += perf_counter() - started
        started = perf_counter()
        try:
            if "INSERT INTO data_publication_source" in sql:
                self.calls.append(("source", 1, 0))
                return SimpleNamespace()
            if "WITH input_keys" in sql:
                requested = json.loads(params["keys"])
                self.calls.append(("lookup", len(requested), len(params["keys"].encode())))
                assert set(params) == {"keys", "publication", "table_name"}
                assert " IN (" not in sql and sql.count("LEFT JOIN LATERAL") == 1
                assert "LEFT JOIN public.data_publication_row c" in sql
                assert "c.publication_id = %(publication)s" in sql
                assert "c.table_name = %(table_name)s" in sql
                assert "c.row_key = jsonb_build_array" in sql
                assert 'OFFSET 0) p ON true' in sql
                mapped = []
                for item in requested:
                    key = item["trade_date"], item["ts_code"]
                    candidate, public = self.candidates.get(key), self.public.get(key)
                    row = (candidate["row_data"] if candidate is not None else public) or {}
                    mapped.append({**{c.name: None for c in StockFactorDaily.__table__.columns},
                                   **row, "_key_0": date.fromisoformat(key[0]), "_key_1": key[1],
                                   "_has_current": (not candidate["is_deleted"]
                                                    if candidate is not None
                                                    else public is not None),
                                   "_publication_base": public, "_transaction_now": NOW})
                return SimpleNamespace(mappings=lambda: mapped)
            if "INSERT INTO public.data_publication_row" in sql:
                rows = json.loads(params["rows"])
                self.calls.append(("store", len(rows), len(params["rows"].encode())))
                updates = sql.split("DO UPDATE SET", 1)[1]
                assert '"base_row"=' not in updates
                for row in rows:
                    key = tuple(row["row_key"])
                    if key in self.candidates:
                        row["base_row"] = self.candidates[key]["base_row"]
                    self.candidates[key] = row
                return SimpleNamespace()
            raise AssertionError("UNEXPECTED_STATEMENT")
        finally:
            self.fake_io_seconds += perf_counter() - started


def rows_for(size):
    return [{"trade_date": NOW.date(), "ts_code": f"{i:06d}.SZ", "calc_run_id": IDENTITY,
             "adj_close": 12.125, "config_hash": "synthetic", "calculated_at": NOW}
            for i in range(size)]


def run_case(size, previous=False, cancel_at=None, wrong_source=False, owner_missing=False):
    cls, namespace = workspace_type(previous)
    db = RecordingSession()
    ws = cls()
    ws.db, ws.job_id = db, IDENTITY
    rows = rows_for(size)
    if wrong_source:
        rows[0]["calc_run_id"] = UUID(int=99)
    if owner_missing:
        db.owner = None
    checks = []
    stop = JobCancelled("OFFLINE_CANCEL")

    def checkpoint():
        checks.append(1)
        if len(checks) == cancel_at:
            raise stop

    namespace["checkpoint"] = checkpoint
    phases = Counter()
    for name in ("register_source", "_lookup_batch", "_store_batch"):
        original = getattr(ws, name)

        def timed(*args, _method=original, _name=name, **kwargs):
            started = perf_counter()
            try:
                return _method(*args, **kwargs)
            finally:
                phases[_name] += perf_counter() - started

        setattr(ws, name, timed)
    started = perf_counter()
    error = None
    try:
        for _ in range(2):  # Same keys twice: retained candidates must be idempotent.
            assert ws.upsert(StockFactorDaily, rows, ["trade_date", "ts_code"]) == size
    except (JobCancelled, JobOwnershipLost, ValueError) as exc:
        error = type(exc).__name__ + ":" + str(exc)
        if isinstance(exc, JobCancelled):
            assert exc is stop
    elapsed = perf_counter() - started
    wire = json.dumps(list(db.candidates.values()), sort_keys=True, allow_nan=False).encode()
    result = dict(rows=size, error=error, candidate_count=len(db.candidates),
                  output_sha256=hashlib.sha256(wire).hexdigest(), checkpoints=len(checks),
                  execute_counts=dict(Counter(k for k, _, _ in db.calls)), owner_gets=db.owner_gets,
                  max_lookup_rows=max((n for k, n, _ in db.calls if k == "lookup"), default=0),
                  max_lookup_json_bytes=max(
                      (b for k, _, b in db.calls if k == "lookup"), default=0),
                  max_store_rows=max((n for k, n, _ in db.calls if k == "store"), default=0),
                  total_seconds=elapsed, phases_seconds=dict(phases),
                  sqlalchemy_compile_seconds=db.compile_seconds,
                  fake_io_seconds=db.fake_io_seconds,
                  residual_python_seconds=max(0.0, elapsed - sum(phases.values())))
    return result


class CandidateOfflineTests(unittest.TestCase):
    def test_alternating_bounded_scales(self):
        # S1-S4 stock counts, ONE-DAY slices, not the full frozen datasets.
        for label, size in (("S1-day", 4), ("S2-day", 150), ("S3-day", 752),
                            ("S4-day", 2165), ("boundary-500", 500), ("S2-month", 3450)):
            for round_index in range(3):
                order = (True, False) if round_index % 2 == 0 else (False, True)
                pair = {old: run_case(size, old) for old in order}
                before, current = pair[True], pair[False]
                self.assertEqual(before["output_sha256"], current["output_sha256"])
                self.assertEqual(before["execute_counts"], current["execute_counts"])
                self.assertIsNone(current["error"])
                batches = (size + 499) // 500
                self.assertEqual(current["execute_counts"],
                                 {"source": 2, "lookup": 2 * batches, "store": 2 * batches})
                self.assertEqual(current["candidate_count"], size)
                self.assertLessEqual(current["max_lookup_rows"], 500)
                self.assertLessEqual(current["max_store_rows"], 500)
                EVIDENCE.append(dict(scale=label, round=round_index + 1,
                                     order=["baseline" if old else "current" for old in order],
                                     baseline=before, current=current))

    def test_cancel_and_fail_closed(self):
        for kwargs, expected, written in (({"cancel_at": 2}, "JobCancelled:OFFLINE_CANCEL", 500),
                                          ({"wrong_source": True},
                                           "ValueError:PUBLICATION_SOURCE_MISMATCH", 0),
                                          ({"owner_missing": True},
                                           "JobOwnershipLost:PUBLICATION_SOURCE_NOT_OWNED", 0)):
            before, current = run_case(501, True, **kwargs), run_case(501, False, **kwargs)
            self.assertEqual(current["error"], expected)
            self.assertEqual(current["candidate_count"], written)
            self.assertEqual(before["output_sha256"], current["output_sha256"])
            self.assertEqual(before["execute_counts"], current["execute_counts"])
            EVIDENCE.append(dict(control=kwargs, baseline=before, current=current))

    def test_candidate_shadows_public_and_preserves_first_preimage(self):
        cls, namespace = workspace_type()
        db, row = RecordingSession(), rows_for(1)[0]
        ws = cls()
        ws.db, ws.job_id = db, IDENTITY
        key = NOW.date().isoformat(), row["ts_code"]
        db.public[key] = namespace["_json"]({**row, "adj_close": 7.0})
        ws.upsert(StockFactorDaily, [row], ["trade_date", "ts_code"])
        self.assertEqual(db.candidates[key]["base_row"]["adj_close"], 7.0)
        db.public[key] = {**db.public[key], "adj_close": 9.0}
        ws.upsert(StockFactorDaily, [{**row, "adj_close": 99.0}],
                  ["trade_date", "ts_code"], update_columns=[])
        self.assertEqual(db.candidates[key]["row_data"]["adj_close"], 12.125)
        self.assertEqual(db.candidates[key]["base_row"]["adj_close"], 7.0)


def load_engine():
    name = "factor_recovery05_real_engine"
    if name not in sys.modules:
        path = ROOT / "backend/app/services/factors/engine.py"
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


class FactorEngineOfflineTests(unittest.TestCase):
    def test_real_engine_repeat_and_cancellation(self):
        engine = load_engine()
        days = pd.bdate_range("2024-01-01", periods=300).date
        daily = pd.DataFrame([dict(trade_date=day, ts_code=f"{stock:06d}.SZ",
                                   open=10 + i / 100, high=11 + i / 100,
                                   low=9 + i / 100, close=10.5 + i / 100,
                                   vol=1000, amount=100000000)
                              for stock in range(4) for i, day in enumerate(days)])
        adj = daily[["trade_date", "ts_code"]].assign(adj_factor=1.0)
        status = daily[["trade_date", "ts_code"]].assign(is_active=True, is_suspended=False,
                                                         is_st=False, st_status_unknown=False)
        basic = pd.DataFrame([dict(ts_code=f"{i:06d}.SZ", list_date=date(2020, 1, 1),
                                   delist_date=None) for i in range(4)])
        args = dict(daily=daily, adj_factor=adj, stock_basic=basic, index_daily=None,
                    benchmark_code="000300.SH", start=days[-23], end=days[-1],
                    config=engine.FactorConfig(), trade_status=status, optimize_cpu=False)
        first = None
        timings = []
        for _ in range(2):
            checks = []
            started = perf_counter()
            result = engine.calculate_stock_factors(
                **args, check_cancelled=lambda checks=checks: checks.append(1))
            timings.append(perf_counter() - started)
            self.assertEqual(len(checks), 5)
            self.assertEqual(len(result), 92)
            if first is None:
                first = result
            else:
                pd.testing.assert_frame_equal(first, result, check_exact=True)
        for cancel_at in range(1, 6):
            checks = []
            stopped = JobCancelled("OFFLINE_FACTOR_CANCEL")

            def checkpoint(checks=checks, stopped=stopped, cancel_at=cancel_at):
                checks.append(1)
                if len(checks) == cancel_at:
                    raise stopped

            with self.assertRaises(JobCancelled) as caught:
                engine.calculate_stock_factors(**args, check_cancelled=checkpoint)
            self.assertIs(caught.exception, stopped)
            self.assertEqual(len(checks), cancel_at)
        wire = first.to_json(orient="split", date_format="iso", double_precision=15)
        EVIDENCE.append(dict(engine_rows=92, input_rows=1200, seconds=timings,
                             output_sha256=hashlib.sha256(wire.encode()).hexdigest(),
                             exact_repeat_equal=True, cancellation_boundaries_passed=5))
