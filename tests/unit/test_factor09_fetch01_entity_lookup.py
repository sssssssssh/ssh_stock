"""Unit tests for FETCH-01-R2 opt-in entity-key + trade-date LATERAL OFFSET 0 optimization,
write/read key invariants, OFF write-semantics preservation, V1-V5 policy compatibility,
no-active-policy behavior, and combined-flag precedence.
"""

from __future__ import annotations

import uuid
from datetime import date
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from app.core.config import Settings
from app.models.market_data import MarketDaily, StockTradeStatusDaily
from app.services import calculation_policy as cp
from app.services import data_publication as dp


def test_entity_lookup_opt_defaults_false_and_freezes_v1_to_v5():
    settings_off = Settings(_env_file=None)
    assert settings_off.publication_entity_lookup_optimization_enabled is False
    assert cp.entity_lookup_opt_enabled(settings_off) is False  # No active policy -> False

    src = cp.runtime_source()
    job = SimpleNamespace(id=uuid.uuid4(), job_metadata={}, target_trade_date=None)
    base_rec = cp.ExecutionPolicy.freeze(job, settings_off, source=src).record
    assert base_rec["publication_entity_lookup_optimization_enabled"] is False
    settings_on = Settings(_env_file=None, publication_entity_lookup_optimization_enabled=True)

    for v in range(1, 6):
        ver_rec = dict(base_rec)
        ver_rec["schema_version"] = getattr(cp, f"EXECUTION_SCHEMA_V{v}")
        for min_ver, field in (
            (5, "publication_candidate_analyze_enabled"),
            (4, "recalculation_latency_optimization_enabled"),
            (3, "publication_candidate_lookup_optimization_enabled"),
            (2, "source_verify_optimization_enabled"),
        ):
            if v < min_ver:
                ver_rec.pop(field, None)
        ver_rec.pop("publication_entity_lookup_optimization_enabled", None)

        # Absent -> accepted when OFF, rejected when ON
        j_abs = SimpleNamespace(
            id=job.id, job_metadata={"calculation_execution": dict(ver_rec)}, target_trade_date=None
        )
        assert cp.ExecutionPolicy.freeze(j_abs, settings_off, source=src).record["job_id"] == str(
            job.id
        )
        with pytest.raises(cp.PolicyChanged):
            cp.ExecutionPolicy.freeze(j_abs, settings_on, source=src)

        # Strict bool False / True must match runtime setting
        j_false = SimpleNamespace(
            id=job.id,
            job_metadata={
                "calculation_execution": {
                    **ver_rec,
                    "publication_entity_lookup_optimization_enabled": False,
                }
            },
            target_trade_date=None,
        )
        assert cp.ExecutionPolicy.freeze(j_false, settings_off, source=src).record["job_id"] == str(
            job.id
        )
        with pytest.raises(cp.PolicyChanged):
            cp.ExecutionPolicy.freeze(j_false, settings_on, source=src)

        j_true = SimpleNamespace(
            id=job.id,
            job_metadata={
                "calculation_execution": {
                    **ver_rec,
                    "publication_entity_lookup_optimization_enabled": True,
                }
            },
            target_trade_date=None,
        )
        assert cp.ExecutionPolicy.freeze(j_true, settings_on, source=src).record["job_id"] == str(
            job.id
        )
        with pytest.raises(cp.PolicyChanged):
            cp.ExecutionPolicy.freeze(j_true, settings_off, source=src)

        # Non-bool invalid types -> rejected in both OFF and ON
        for bad_val in (1, 0, "true", "false", None, [], {}):
            j_bad = SimpleNamespace(
                id=job.id,
                job_metadata={
                    "calculation_execution": {
                        **ver_rec,
                        "publication_entity_lookup_optimization_enabled": bad_val,
                    }
                },
                target_trade_date=None,
            )
            with pytest.raises(cp.PolicyChanged):
                cp.ExecutionPolicy.freeze(j_bad, settings_off, source=src)
            with pytest.raises(cp.PolicyChanged):
                cp.ExecutionPolicy.freeze(j_bad, settings_on, source=src)

    # Mid-run flip detection via policy.guard()
    pol = cp.ExecutionPolicy.freeze(
        SimpleNamespace(id=uuid.uuid4(), job_metadata={}, target_trade_date=None),
        settings_off,
        source=src,
    )
    tok = cp.active_policy.set(pol)
    try:
        assert cp.entity_lookup_opt_enabled(settings_off) is False
        with pytest.raises(cp.PolicyChanged):
            cp.entity_lookup_opt_enabled(settings_on)
    finally:
        cp.active_policy.reset(tok)


def test_lookup_batch_precedence_and_sql_shapes():
    executed_sql: list[str] = []

    class _FakeResult:
        def mappings(self):
            return []

    class _FakeDb:
        def __init__(self):
            self.info = {"calculation_job_id": uuid.uuid4()}
            self.bind = MagicMock()

        def get_bind(self):
            return self.bind

        def execute(self, stmt, params=None):
            executed_sql.append(str(stmt))
            return _FakeResult()

    job = SimpleNamespace(
        id=uuid.uuid4(), execution_token="tok-1", job_type="recalculate", parent_job_id=None
    )
    ws = dp.PublicationWorkspace(_FakeDb(), job)

    # 1. Both OFF -> plain LEFT JOIN
    executed_sql.clear()
    with (
        patch("app.services.calculation_policy.entity_lookup_opt_enabled", return_value=False),
        patch("app.services.calculation_policy.candidate_lookup_opt_enabled", return_value=False),
    ):
        ws._lookup_batch(
            StockTradeStatusDaily,
            [{"trade_date": date(2026, 2, 5), "ts_code": "000001.SZ"}],
        )
    assert any("LEFT JOIN public.data_publication_row c" in s for s in executed_sql)
    assert not any("c.entity_key = i.ts_code" in s for s in executed_sql)

    # 2. Entity lookup ON, candidate_lookup OFF -> LATERAL UNION ALL + NULL branch + OFFSET 0
    executed_sql.clear()
    with (
        patch("app.services.calculation_policy.entity_lookup_opt_enabled", return_value=True),
        patch("app.services.calculation_policy.candidate_lookup_opt_enabled", return_value=False),
    ):
        ws._lookup_batch(
            StockTradeStatusDaily,
            [{"trade_date": date(2026, 2, 5), "ts_code": "000001.SZ"}],
        )
    sql_on = "\n".join(executed_sql)
    assert "c.trade_date = i.trade_date" in sql_on
    assert "c.entity_key = i.ts_code" in sql_on
    assert "c.entity_key IS NULL" in sql_on
    assert "AND EXISTS (" in sql_on
    assert "_nl.entity_key IS NULL" in sql_on
    assert "OFFSET 0" in sql_on

    # 3. Both ON -> candidate_lookup_opt_enabled takes explicit deterministic priority
    executed_sql.clear()
    with (
        patch("app.services.calculation_policy.entity_lookup_opt_enabled", return_value=True),
        patch("app.services.calculation_policy.candidate_lookup_opt_enabled", return_value=True),
    ):
        ws._lookup_batch(
            StockTradeStatusDaily,
            [{"trade_date": date(2026, 2, 5), "ts_code": "000001.SZ"}],
        )
    sql_both = "\n".join(executed_sql)
    assert "cand AS MATERIALIZED" in sql_both
    assert "c.entity_key = i.ts_code" not in sql_both

    # 4. Non-ts_code table (MarketDaily) stays on original LEFT JOIN
    executed_sql.clear()
    with (
        patch("app.services.calculation_policy.entity_lookup_opt_enabled", return_value=True),
        patch("app.services.calculation_policy.candidate_lookup_opt_enabled", return_value=False),
    ):
        ws._lookup_batch(MarketDaily, [{"trade_date": date(2026, 2, 5)}])
    sql_mkt = "\n".join(executed_sql)
    assert "LEFT JOIN public.data_publication_row c" in sql_mkt
    assert "c.entity_key" not in sql_mkt


def test_delete_keys_off_preserves_legacy_null_and_on_writes_entity_key():
    stored: list[dict] = []
    job = SimpleNamespace(
        id=uuid.uuid4(), execution_token="tok-2", job_type="recalculate", parent_job_id=None
    )
    db = SimpleNamespace(info={"calculation_job_id": job.id}, get_bind=lambda: MagicMock())
    ws = dp.PublicationWorkspace(db, job)
    ws._lookup = lambda model, payload, public=False: {}
    ws._store = lambda rows: stored.extend(rows)

    with patch("app.services.calculation_policy.entity_lookup_opt_enabled", return_value=False):
        ws.delete_keys(StockTradeStatusDaily, [(date(2026, 2, 5), "000001.SZ")])
    assert stored[-1]["is_deleted"] is True
    assert stored[-1]["entity_key"] is None

    with patch("app.services.calculation_policy.entity_lookup_opt_enabled", return_value=True):
        ws.delete_keys(StockTradeStatusDaily, [(date(2026, 2, 5), "000001.SZ")])
    assert stored[-1]["is_deleted"] is True
    assert stored[-1]["entity_key"] == "000001.SZ"


def test_staged_candidate_row_validator_rejects_inconsistent_aux_columns():
    d = date(2026, 2, 5)
    valid_live = {
        "table_name": "stock_trade_status_daily",
        "row_key": (d, "000001.SZ"),
        "row_data": {"trade_date": d, "ts_code": "000001.SZ"},
        "is_deleted": False,
        "trade_date": d,
        "entity_key": "000001.SZ",
    }
    dp._validate_staged_candidate_rows([valid_live])

    # Inconsistent entity_key on tombstone -> rejected
    with pytest.raises(ValueError, match="PUBLICATION_CANDIDATE_KEY_MISMATCH"):
        dp._validate_staged_candidate_rows(
            [{**valid_live, "is_deleted": True, "row_data": None, "entity_key": "000002.SZ"}]
        )
    # NULL entity_key on live row -> rejected
    with pytest.raises(ValueError, match="PUBLICATION_CANDIDATE_KEY_MISMATCH"):
        dp._validate_staged_candidate_rows([{**valid_live, "entity_key": None}])
    # Mismatched outer trade_date vs row_key date -> rejected
    with pytest.raises(ValueError, match="PUBLICATION_CANDIDATE_KEY_MISMATCH"):
        dp._validate_staged_candidate_rows([{**valid_live, "trade_date": date(2026, 2, 6)}])
    # Mismatched algo_version in stock_state_daily (pg_control.py corrupt_version counterexample)
    with pytest.raises(ValueError, match="PUBLICATION_CANDIDATE_KEY_MISMATCH"):
        dp._validate_staged_candidate_rows(
            [
                {
                    "table_name": "stock_state_daily",
                    "row_key": (d, "000001.SZ", "v1.0"),
                    "row_data": {
                        "trade_date": d,
                        "ts_code": "000001.SZ",
                        "algo_version": "v2.0",
                    },
                    "is_deleted": False,
                    "trade_date": d,
                    "entity_key": "000001.SZ",
                }
            ]
        )
    # Mismatched dataset in data_quality_daily -> rejected
    with pytest.raises(ValueError, match="PUBLICATION_CANDIDATE_KEY_MISMATCH"):
        dp._validate_staged_candidate_rows(
            [
                {
                    "table_name": "data_quality_daily",
                    "row_key": (d, "stock_factor_daily"),
                    "row_data": {"trade_date": d, "dataset": "market_daily"},
                    "is_deleted": False,
                    "trade_date": d,
                    "entity_key": None,
                }
            ]
        )
    # JSON type mismatch: int 1 in row_key vs str "1" in row_data (R3 review counterexample!)
    with pytest.raises(ValueError, match="PUBLICATION_CANDIDATE_KEY_MISMATCH"):
        dp._validate_staged_candidate_rows(
            [
                {
                    "table_name": "stock_state_daily",
                    "row_key": (d, "000001.SZ", 1),
                    "row_data": {
                        "trade_date": d,
                        "ts_code": "000001.SZ",
                        "algo_version": "1",
                    },
                    "is_deleted": False,
                    "trade_date": d,
                    "entity_key": "000001.SZ",
                }
            ]
        )
    # Valid int key (sector_id) accepted; bool True rejected for int key
    dp._validate_staged_candidate_rows(
        [
            {
                "table_name": "sector_factor_daily",
                "row_key": (d, 101),
                "row_data": {"trade_date": d, "sector_id": 101},
                "is_deleted": False,
                "trade_date": d,
                "entity_key": None,
            }
        ]
    )
    with pytest.raises(ValueError, match="PUBLICATION_CANDIDATE_KEY_MISMATCH"):
        dp._validate_staged_candidate_rows(
            [
                {
                    "table_name": "sector_factor_daily",
                    "row_key": (d, True),
                    "row_data": {"trade_date": d, "sector_id": True},
                    "is_deleted": False,
                    "trade_date": d,
                    "entity_key": None,
                }
            ]
        )


def test_r5_staged_validation_int_ranges_floats_and_malformed_payload():
    """R5: sector_id (int4) & signal_id (int8) enforce exact PG ranges, reject 1.0/1.5/bool/1e24,
    reject non-object row_data (e.g. []) and empty strings on live rows.
    """
    d = date(2026, 2, 5)
    # Valid int4 boundaries
    for valid_sid in (-(2**31), 1, 2**31 - 1):
        dp._validate_staged_candidate_rows(
            [
                {
                    "table_name": "sector_factor_daily",
                    "row_key": (d, valid_sid),
                    "row_data": {"trade_date": d, "sector_id": valid_sid},
                    "is_deleted": False,
                    "trade_date": d,
                    "entity_key": None,
                }
            ]
        )
    # Valid int8 boundaries
    for valid_sig in (-(2**63), 1, 2**63 - 1):
        dp._validate_staged_candidate_rows(
            [
                {
                    "table_name": "signal_forward_eval",
                    "row_key": (valid_sig, "eval_v1", "NEXT_OPEN"),
                    "row_data": {
                        "signal_id": valid_sig,
                        "eval_version": "eval_v1",
                        "entry_basis": "NEXT_OPEN",
                    },
                    "is_deleted": False,
                    "trade_date": None,
                    "entity_key": None,
                }
            ]
        )
    # Rejected sector_id values: float 1.0, 1.5, out-of-range int4, 10**24
    for bad_sid in (1.0, 1.5, -(2**31) - 1, 2**31, 10**24, "1", True):
        with pytest.raises(
            ValueError, match="PUBLICATION_CANDIDATE_KEY_MISMATCH:sector_factor_daily"
        ):
            dp._validate_staged_candidate_rows(
                [
                    {
                        "table_name": "sector_factor_daily",
                        "row_key": (d, bad_sid),
                        "row_data": {"trade_date": d, "sector_id": bad_sid},
                        "is_deleted": False,
                        "trade_date": d,
                        "entity_key": None,
                    }
                ]
            )
    # Rejected signal_id out-of-range int8
    for bad_sig in (-(2**63) - 1, 2**63, 1.0, 1.5):
        with pytest.raises(
            ValueError, match="PUBLICATION_CANDIDATE_KEY_MISMATCH:signal_forward_eval"
        ):
            dp._validate_staged_candidate_rows(
                [
                    {
                        "table_name": "signal_forward_eval",
                        "row_key": (bad_sig, "eval_v1", "NEXT_OPEN"),
                        "row_data": {
                            "signal_id": bad_sig,
                            "eval_version": "eval_v1",
                            "entry_basis": "NEXT_OPEN",
                        },
                        "is_deleted": False,
                        "trade_date": None,
                        "entity_key": None,
                    }
                ]
            )
    # Rejected non-dict row_data ([]) on live row
    with pytest.raises(ValueError, match="PUBLICATION_CANDIDATE_KEY_MISMATCH:sector_factor_daily"):
        dp._validate_staged_candidate_rows(
            [
                {
                    "table_name": "sector_factor_daily",
                    "row_key": (d, 1),
                    "row_data": [],
                    "is_deleted": False,
                    "trade_date": d,
                    "entity_key": None,
                }
            ]
        )
    # Rejected empty string in string PK column
    with pytest.raises(ValueError, match="PUBLICATION_CANDIDATE_KEY_MISMATCH:stock_state_daily"):
        dp._validate_staged_candidate_rows(
            [
                {
                    "table_name": "stock_state_daily",
                    "row_key": (d, "000001.SZ", ""),
                    "row_data": {"trade_date": d, "ts_code": "000001.SZ", "algo_version": ""},
                    "is_deleted": False,
                    "trade_date": d,
                    "entity_key": "000001.SZ",
                }
            ]
        )
