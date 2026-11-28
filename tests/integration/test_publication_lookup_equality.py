"""R5 point-lookup equivalence; run only in a newly owned synthetic PG17 DB.

Uses the existing isolated_contract_database fixture (unique DB + migrations).
Never supply a retained workload database as TEST_DATABASE_URL.
"""

import json
import re
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

import pytest
from app.models.data_publication import DataPublication, DataPublicationRow
from app.models.market_data import StockFactorDaily, StockStateDaily
from app.repositories.job_run import update_job
from app.repositories.upsert import upsert_rows
from sqlalchemy import func, select, text

from tests.integration.test_data_publication import (
    DAY,
    candidate,
    sample_row,
    seed_published,
)
from tests.integration.test_data_publication import publication_db as _publication_db

publication_db = _publication_db  # Preserve pytest discovery without shadowing an import.


class Capture:
    def execute(self, statement, params):
        self.statement, self.params = str(statement), params
        return self

    def mappings(self):
        return []


def nodes(plan):
    yield plan
    for child in plan.get("Plans", []):
        yield from nodes(child)


def assert_candidate_lookup_plan(plan):
    def equalities(condition, columns):
        return (not any(operator in condition for operator in ("<", ">", "!", " OR "))
                and all(re.search(
                    rf"\b{column}\b(?:\s|\)|::[\w.]+)*=(?!=)"
                    rf"|=(?:\s|\()*(?:\w+\.)?{column}\b", condition)
                        for column in columns))

    candidates = [node for node in nodes(plan)
                  if node.get("Relation Name") == "data_publication_row"]
    indexed = [node for node in candidates
               if node.get("Node Type") in ("Index Scan", "Index Only Scan")]
    pk_probe = any(
        node.get("Index Name") == "pk_data_publication_row"
        and equalities(node.get("Index Cond", ""),
                       ("publication_id", "table_name", "row_key"))
        for node in indexed
    )
    subset_hash_join = len(candidates) == 1 and any(
        node.get("Actual Loops") == 1
        and equalities(" AND ".join(node.get(key, "") for key in (
            "Index Cond", "Recheck Cond", "Filter",
        )), ("publication_id", "table_name"))
        and any(join.get("Node Type") == "Hash Join"
                and "jsonb_build_array" in join.get("Hash Cond", "")
                and equalities(join.get("Hash Cond", ""), ("row_key",))
                and any(child is node for child in nodes(join))
                for join in nodes(plan))
        for node in candidates
        if node.get("Node Type") in (
            "Index Scan", "Index Only Scan", "Bitmap Heap Scan", "Seq Scan",
        )
    )
    diagnostic = [{key: node[key] for key in (
        "Node Type", "Index Name", "Index Cond", "Hash Cond", "Actual Loops"
    ) if key in node} for node in nodes(plan)
        if node in candidates or node.get("Node Type") == "Hash Join"]
    assert pk_probe or subset_hash_join, f"Unexpected candidate lookup plan: {diagnostic!r}"[:2000]


def test_mixed_500_lookup_matches_old_range_and_pk_plan(publication_db):
    factory, engine = publication_db
    source = seed_published(factory)
    payload = [dict(sample_row(StockFactorDaily, source, Decimal("12.125")),
                    ts_code=f"R5{i:04d}.SZ", exclusion_reason="public-before") for i in range(500)]
    # Five equal groups: neither, public only, candidate only, both, tombstone.
    with factory() as db:
        upsert_rows(db, StockFactorDaily, [row for i, row in enumerate(payload)
                                         if i % 5 in (1, 3, 4)],
                    ["trade_date", "ts_code"])
        db.commit()
    with candidate(factory, engine) as (db, job):
        ws = db.info["publication_workspace"]
        staged = [dict(row, calc_run_id=job.id, adj_close=Decimal("23.5"), exclusion_reason=None)
                  for i, row in enumerate(payload) if i % 5 in (2, 3, 4)]
        ws.upsert(StockFactorDaily, staged, ["trade_date", "ts_code"])
        db.commit()
        ws.delete_keys(StockFactorDaily, [(DAY, row["ts_code"])
                                         for i, row in enumerate(payload) if i % 5 == 4])
        db.commit()

        capture = Capture()
        original_db = ws.db
        try:
            ws.db = capture
            ws._lookup_batch(StockFactorDaily, payload)
        finally:
            ws.db = original_db
        sql, params = capture.statement, capture.params
        equality = """LEFT JOIN public.data_publication_row c
              ON c.publication_id = :publication
              AND c.table_name = :table_name
              AND c.row_key = jsonb_build_array(i."trade_date",i."ts_code")"""
        legacy = """LEFT JOIN LATERAL (SELECT * FROM public.data_publication_row c
              WHERE (c.publication_id,c.table_name,c.row_key) >=
                (:publication,:table_name,jsonb_build_array(i."trade_date",i."ts_code"))
              AND (c.publication_id,c.table_name,c.row_key) <=
                (:publication,:table_name,jsonb_build_array(i."trade_date",i."ts_code"))
              ORDER BY c.publication_id,c.table_name,c.row_key LIMIT 1) c ON true"""
        assert sql.count(equality) == 1
        current = db.execute(text(sql), params).mappings().all()
        old = db.execute(text(sql.replace(equality, legacy)), params).mappings().all()
        def by_key(rows):
            return {row["_key_1"]: dict(row) for row in rows}
        assert len(current) == len(old) == 500
        assert by_key(current) == by_key(old)
        result = by_key(current)
        for i, requested in enumerate(payload):
            row = result[requested["ts_code"]]
            assert row["_key_0"] == DAY
            assert row["_has_current"] == (i % 5 in (1, 2, 3))
            assert (row["_publication_base"] is not None) == (i % 5 in (1, 3, 4))
            if i % 5 in (2, 3):
                assert row["calc_run_id"] == job.id
                assert row["adj_close"] == 23.5
                assert row["exclusion_reason"] is None
            if i % 5 in (3, 4):
                assert row["_publication_base"]["adj_close"] == 12.125
                assert row["_publication_base"]["calc_run_id"] == str(source)
                assert row["_publication_base"]["exclusion_reason"] == "public-before"
            if i % 5 == 1:
                assert row["exclusion_reason"] == "public-before"
            if i % 5 == 4:
                assert row["calc_run_id"] is None and row["adj_close"] is None
                assert row["exclusion_reason"] is None
        # Small fixtures may otherwise prefer a sequential scan. Accept an exact
        # PK probe or one scoped candidate scan joined by row_key equality.
        # This is a plan-shape check, not an end-to-end performance measurement.
        db.execute(text("SET LOCAL enable_seqscan = off"))
        plan = db.execute(text("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + sql), params).scalar()
        assert_candidate_lookup_plan(plan[0]["Plan"])


def test_state_jsonb_candidate_and_public_preimage_match_old_range(publication_db):
    factory, engine = publication_db
    source = seed_published(factory)
    public_reasons = {"origin": "public", "nested": {"codes": ["A", None, 7], "ok": True}}
    candidate_reasons = {"origin": "candidate", "nested": {"codes": ["B", False], "score": 2.5}}
    public_row = dict(sample_row(StockStateDaily, source), reason_codes=public_reasons)
    keys = ["trade_date", "ts_code", "algo_version"]
    with factory() as db:
        upsert_rows(db, StockStateDaily, [public_row], keys)
        db.commit()
    with candidate(factory, engine) as (db, job):
        ws = db.info["publication_workspace"]
        staged = dict(public_row, calc_run_id=job.id, reason_codes=candidate_reasons)
        ws.upsert(StockStateDaily, [staged], keys)
        db.commit()
        capture = Capture()
        original_db = ws.db
        try:
            ws.db = capture
            ws._lookup_batch(StockStateDaily, [staged])
        finally:
            ws.db = original_db
        sql, params = capture.statement, capture.params
        equality = '''LEFT JOIN public.data_publication_row c
              ON c.publication_id = :publication
              AND c.table_name = :table_name
              AND c.row_key = jsonb_build_array(i."trade_date",i."ts_code",i."algo_version")'''
        legacy = '''LEFT JOIN LATERAL (SELECT * FROM public.data_publication_row c
              WHERE (c.publication_id,c.table_name,c.row_key) >=
                (:publication,:table_name,jsonb_build_array(i."trade_date",i."ts_code",i."algo_version"))
              AND (c.publication_id,c.table_name,c.row_key) <=
                (:publication,:table_name,jsonb_build_array(i."trade_date",i."ts_code",i."algo_version"))
              ORDER BY c.publication_id,c.table_name,c.row_key LIMIT 1) c ON true'''
        assert sql.count(equality) == 1
        current = dict(db.execute(text(sql), params).mappings().one())
        old = dict(db.execute(text(sql.replace(equality, legacy)), params).mappings().one())
        assert current == old
        assert current["_has_current"] is True
        assert type(current["trade_date"]) is date
        assert current["trade_date"] == current["_key_0"] == DAY
        assert isinstance(current["calc_run_id"], UUID)
        assert current["calc_run_id"] == job.id
        assert isinstance(current["reason_codes"], dict)
        assert current["reason_codes"] == candidate_reasons
        base = current["_publication_base"]
        assert isinstance(base["reason_codes"], dict)
        assert base["reason_codes"] == public_reasons
        assert base["trade_date"] == DAY.isoformat()
        assert base["calc_run_id"] == str(source)


def test_jsonb_stringified_keys_and_repeated_writes_preserve_first_preimage(publication_db):
    factory, engine = publication_db
    source = seed_published(factory)
    values = {1: "integer", "1": "last", None: "none", "null": None,
              "nested": [{2: Decimal("12.3400"), "date": DAY, "uuid": source,
                          "中文": [False, datetime.fromisoformat("2026-09-01T10:00:00+08:00")]}]}
    normalized = json.loads(json.dumps(
        values, default=lambda v: v.isoformat() if isinstance(v, (date, datetime)) else str(v),
        allow_nan=False,
    ))
    with candidate(factory, engine) as (db, job):
        ws = db.info["publication_workspace"]
        row = dict(sample_row(StockStateDaily, job.id), reason_codes=values)
        assert ws.upsert(StockStateDaily, [row], ["trade_date", "ts_code", "algo_version"]) == 1
        db.commit()
        staged = db.execute(select(DataPublicationRow).where(
            DataPublicationRow.publication_id == job.id,
            DataPublicationRow.table_name == "stock_state_daily",
        )).scalar_one()
        first_base = staged.base_row
        assert first_base["calc_run_id"] == str(source)
        assert ws._lookup_batch(StockStateDaily, [row])[0][
            (DAY, row["ts_code"], row["algo_version"])
        ]["reason_codes"] == normalized
        assert staged.row_data["reason_codes"] == normalized
        for reasons in ({"replacement": None}, {"中文": [1, True]}):
            assert ws.upsert(StockStateDaily, [dict(row, reason_codes=reasons)],
                             ["trade_date", "ts_code", "algo_version"]) == 1
            db.commit()
            db.expire(staged)
            assert staged.base_row == first_base
            assert staged.row_data["reason_codes"] == reasons
        failed = job.id
        update_job(db, job, status="FAILED")
    with factory() as reader:
        assert reader.scalar(select(StockStateDaily.calc_run_id)) == source
        assert reader.get(DataPublication, failed).state == "ABORTED"


@pytest.mark.parametrize("invalid", [float("nan"), float("inf"), float("-inf"), {(DAY,): 1}],
                         ids=["nan", "infinity", "negative_infinity", "tuple_key"])
def test_late_json_failure_rolls_back_prior_candidate_batch(publication_db, invalid):
    factory, engine = publication_db
    source = seed_published(factory)
    with candidate(factory, engine) as (db, job):
        ws = db.info["publication_workspace"]
        rows = [dict(sample_row(StockStateDaily, job.id), ts_code=f"SIMPLIFY{i:04d}.SZ",
                     reason_codes={"valid": [None, "中文"]}) for i in range(501)]
        rows[-1]["reason_codes"] = {"nested": invalid}
        expected = TypeError if isinstance(invalid, dict) else ValueError
        with pytest.raises(expected):
            ws.upsert(StockStateDaily, rows, ["trade_date", "ts_code", "algo_version"])
        count = select(func.count()).select_from(DataPublicationRow).where(
            DataPublicationRow.publication_id == job.id,
        )
        assert db.scalar(count) == 500
        db.rollback()
        assert db.scalar(count) == 0
        update_job(db, job, status="FAILED")
        failed = job.id
    with factory() as reader:
        assert reader.scalar(select(StockStateDaily.calc_run_id)) == source
        assert reader.scalar(select(func.count()).select_from(StockStateDaily)) == 1
        assert reader.scalar(select(func.count()).select_from(DataPublicationRow).where(
            DataPublicationRow.publication_id == failed,
        )) == 0
        assert reader.get(DataPublication, failed).state == "ABORTED"
