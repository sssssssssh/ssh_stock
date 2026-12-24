"""FACTOR-10 exact equivalence tests for vectorized rolling/shift in calculate_stock_factors."""

from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest
from app.services.factors.engine import FactorConfig, calculate_stock_factors


def _build_fixture(
    *,
    stock_lengths: dict[str, int],
    inject_edge_values: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, date, date]:
    rng = np.random.default_rng(20261224)
    max_days = max(stock_lengths.values())
    all_days = [date(2025, 1, 2) + timedelta(days=i) for i in range(max_days)]
    rows, adj_rows, ts_rows = [], [], []

    for code, n_days in stock_lengths.items():
        px = 10.0 * np.cumprod(1.0 + rng.normal(0.0005, 0.02, n_days))
        for i in range(n_days):
            d = all_days[max_days - n_days + i]
            c = float(px[i])
            o = c * (1.0 + float(rng.normal(0, 0.004)))
            h = max(o, c) * (1.0 + abs(float(rng.normal(0, 0.01))))
            lo = min(o, c) * (1.0 - abs(float(rng.normal(0, 0.01))))
            amt = float(rng.uniform(3e4, 2e5))
            adj = 1.0
            if inject_edge_values and code == "EDGE_ZERO.SZ" and i in (10, 40):
                c = 0.0
                o = 0.0
                h = 0.0
                lo = 0.0
                amt = 0.0
            if inject_edge_values and code == "EDGE_NAN.SZ" and i == 30:
                adj = np.nan
            rows.append((d, code, o, h, lo, c, amt))
            adj_rows.append((d, code, adj))
            ts_rows.append((d, code, True, False, code == "ST_STOCK.SZ", False))

    daily = pd.DataFrame(
        rows, columns=["trade_date", "ts_code", "open", "high", "low", "close", "amount"]
    )
    adj_df = pd.DataFrame(adj_rows, columns=["trade_date", "ts_code", "adj_factor"])
    ts_df = pd.DataFrame(
        ts_rows,
        columns=[
            "trade_date",
            "ts_code",
            "is_active",
            "is_suspended",
            "is_st",
            "st_status_unknown",
        ],
    )
    sb_df = pd.DataFrame(
        [(code, date(2020, 1, 1), None) for code in stock_lengths],
        columns=["ts_code", "list_date", "delist_date"],
    )
    idx_df = pd.DataFrame(
        [(d, "000300.SH", 3500.0 + i) for i, d in enumerate(all_days)],
        columns=["trade_date", "ts_code", "close"],
    )
    return daily, adj_df, sb_df, idx_df, ts_df, all_days[-15], all_days[-1]


@pytest.mark.parametrize("optimize_cpu", [False, True])
def test_vectorized_engine_matches_off_bit_for_bit_across_mixed_lengths_and_edges(
    optimize_cpu: bool,
) -> None:
    daily, adj, sb, idx, ts, start, end = _build_fixture(
        stock_lengths={
            "000001.SZ": 270,
            "000002.SZ": 130,
            "000003.SZ": 61,
            "000004.SZ": 60,
            "000005.SZ": 59,
            "SHORT01.SZ": 1,
            "SHORT02.SZ": 2,
            "ST_STOCK.SZ": 200,
            "EDGE_ZERO.SZ": 150,
            "EDGE_NAN.SZ": 150,
        },
        inject_edge_values=True,
    )
    # Shuffle input order intentionally to prove sort_values(["ts_code", "trade_date"]) handles it
    daily_shuffled = daily.sample(frac=1.0, random_state=7).reset_index(drop=True)
    cfg = FactorConfig()

    off_df = calculate_stock_factors(
        daily_shuffled,
        adj,
        sb,
        idx,
        "000300.SH",
        start,
        end,
        cfg,
        trade_status=ts,
        optimize_cpu=optimize_cpu,
        optimize_latency=False,
    )
    on_df = calculate_stock_factors(
        daily_shuffled,
        adj,
        sb,
        idx,
        "000300.SH",
        start,
        end,
        cfg,
        trade_status=ts,
        optimize_cpu=optimize_cpu,
        optimize_latency=True,
    )
    pd.testing.assert_frame_equal(off_df, on_df, check_exact=True)


def test_vectorized_engine_without_optional_inputs_and_respects_cancel() -> None:
    daily, adj, _, _, _, start, end = _build_fixture(
        stock_lengths={"000001.SZ": 140, "000002.SZ": 140}
    )
    cfg = FactorConfig()
    off_df = calculate_stock_factors(
        daily, adj, None, None, "000300.SH", start, end, cfg,
        trade_status=None, optimize_cpu=True, optimize_latency=False,
    )
    on_df = calculate_stock_factors(
        daily, adj, None, None, "000300.SH", start, end, cfg,
        trade_status=None, optimize_cpu=True, optimize_latency=True,
    )
    pd.testing.assert_frame_equal(off_df, on_df, check_exact=True)

    calls = 0

    def cancel_on_third() -> None:
        nonlocal calls
        calls += 1
        if calls >= 3:
            raise RuntimeError("CANCELLED_IN_TEST")

    with pytest.raises(RuntimeError, match="CANCELLED_IN_TEST"):
        calculate_stock_factors(
            daily, adj, None, None, "000300.SH", start, end, cfg,
            optimize_cpu=True, optimize_latency=True, check_cancelled=cancel_on_third,
        )


def test_read_calculation_frame_tuple_path_matches_mappings_path(monkeypatch) -> None:
    from app.core import config as cfg_mod
    from app.repositories.calculation_frame import read_calculation_frame

    class _FakeStatement:
        def execution_options(self, **kwargs):
            return self

    class _FakeMappings:
        def __init__(self, cols, tuples):
            self._cols = cols
            self._tuples = tuples

        def partitions(self, size):
            for i in range(0, len(self._tuples), size):
                yield [dict(zip(self._cols, r, strict=True)) for r in self._tuples[i : i + size]]

    class _FakeResult:
        def __init__(self, cols, tuples):
            self._cols = cols
            self._tuples = tuples
            self.used_mappings = False
            self.used_tuples = False

        def keys(self):
            return list(self._cols)

        def partitions(self, size):
            self.used_tuples = True
            for i in range(0, len(self._tuples), size):
                yield list(self._tuples[i : i + size])

        def mappings(self):
            self.used_mappings = True
            return _FakeMappings(self._cols, self._tuples)

        def close(self):
            pass

    class _FakeDB:
        def __init__(self, result):
            self._result = result

        def execute(self, stmt):
            return self._result

    cols = ["trade_date", "ts_code", "close", "nullable_col"]
    sample_rows = [
        (date(2025, 1, 2), "000001.SZ", 10.5, None),
        (date(2025, 1, 3), "000001.SZ", 11.0, None),
    ]
    settings = cfg_mod.get_settings()

    # Non-empty: OFF vs ON exact equality
    monkeypatch.setattr(settings, "recalculation_latency_optimization_enabled", False)
    r_off = _FakeResult(cols, sample_rows)
    df_off = read_calculation_frame(_FakeDB(r_off), _FakeStatement(), name="factors.stock_daily")
    assert r_off.used_mappings is True and r_off.used_tuples is False

    monkeypatch.setattr(settings, "recalculation_latency_optimization_enabled", True)
    r_on = _FakeResult(cols, sample_rows)
    df_on = read_calculation_frame(_FakeDB(r_on), _FakeStatement(), name="factors.stock_daily")
    assert r_on.used_tuples is True and r_on.used_mappings is False
    pd.testing.assert_frame_equal(df_off, df_on, check_exact=True)

    # Empty result: OFF vs ON exact equality (both empty RangeIndex(0))
    r_empty_on = _FakeResult(cols, [])
    df_empty_on = read_calculation_frame(
        _FakeDB(r_empty_on), _FakeStatement(), name="factors.stock_daily"
    )
    pd.testing.assert_frame_equal(pd.DataFrame(), df_empty_on, check_exact=True)
