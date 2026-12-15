"""Unit tests for FACTOR-07-R2 automated Stage-1 performance gate evaluator."""

from __future__ import annotations

from scripts.factor07_r2_perf_gate import evaluate_stage1_report


def _variant(ms: float, hits: int, *, temp: int = 0, idx: str = "pk_data_publication_row") -> dict:
    return {
        "execution_time_ms": ms,
        "root_shared_hit_blocks": hits + 1000,
        "root_shared_read_blocks": 0,
        "root_temp_written_blocks": temp,
        "candidate_scan_nodes": [
            {
                "index_name": idx,
                "shared_hit_blocks": hits,
                "shared_read_blocks": 0,
                "rows_removed_by_filter": 0,
            }
        ],
    }


def _healthy_report() -> dict:
    return {
        "scenarios": [
            {
                "scenario": "R1_never_analyzed_47k_0pct_nonmonotonic",
                "output_equivalent_all_three": True,
                "variants": {"CAND": _variant(3.4, 1500)},
            },
            {
                "scenario": "R2_stale_mcv_47k_state_0pct_nonmonotonic",
                "output_equivalent_all_three": True,
                "variants": {"CAND": _variant(3.6, 1500)},
            },
            {
                "scenario": "R3_analyzed_multitable_factor_0pct_nonmonotonic",
                "output_equivalent_all_three": True,
                "variants": {"CAND": _variant(3.5, 1500)},
            },
            {
                "scenario": "R1_never_analyzed_47k_50pct_mixed",
                "output_equivalent_all_three": True,
                "variants": {"CAND": _variant(3.9, 1750)},
            },
            {
                "scenario": "UNCOMMITTED_9K_0pct_nonmonotonic",
                "output_equivalent_all_three": True,
                "variants": {"CAND": _variant(4.1, 1500)},
            },
            {
                "scenario": "SCALE_100k_0pct_nonmonotonic",
                "output_equivalent_all_three": True,
                "variants": {"CAND": _variant(4.2, 2000)},
            },
        ],
        "chunked_sawtooth": [
            {
                "scenario": "SAWTOOTH_chunk2_batch1",
                "output_equivalent_all_three": True,
                "variants": {"CAND": _variant(3.0, 1500)},
            },
            {
                "scenario": "SAWTOOTH_chunk2_batch6",
                "output_equivalent_all_three": True,
                "variants": {"CAND": _variant(3.5, 1500)},
            },
        ],
        "multi_key_equivalence": [
            {
                "scenario": "EQUIV_stock_factor_daily",
                "output_equivalent_all_three": True,
                "variants": {"CAND": _variant(1.2, 16)},
            }
        ],
    }


def test_healthy_exact_lookup_passes_all_nine_gates():
    res = evaluate_stage1_report(_healthy_report(), variant="CAND")
    assert all(res["gates"].values())
    assert res["failure_count"] == 0


def test_counterexample_r1_nonmonotonic_6241ms_fails():
    report = _healthy_report()
    report["scenarios"][0]["variants"]["CAND"] = _variant(6241.585, 270500)
    res = evaluate_stage1_report(report, variant="CAND")
    assert res["gates"]["output_equivalence_pass"] is True
    assert res["gates"]["temp_spill_pass"] is True
    assert res["gates"]["index_access_cost_pass"] is False
    assert res["gates"]["nonmonotonic_miss_pass"] is False
    assert res["gates"]["query_latency_pass"] is False
    assert res["gates"]["stage1_pass"] is False


def test_counterexample_r2_stale_mcv_6397ms_fails():
    report = _healthy_report()
    report["scenarios"][1]["variants"]["CAND"] = _variant(6397.500, 527350)
    res = evaluate_stage1_report(report, variant="CAND")
    assert res["gates"]["index_access_cost_pass"] is False
    assert res["gates"]["nonmonotonic_miss_pass"] is False
    assert res["gates"]["query_latency_pass"] is False
    assert res["gates"]["stage1_pass"] is False


def test_counterexample_r3_483650_blocks_fails():
    report = _healthy_report()
    report["scenarios"][2]["variants"]["CAND"] = _variant(6278.355, 483650)
    res = evaluate_stage1_report(report, variant="CAND")
    assert res["gates"]["index_access_cost_pass"] is False
    assert res["gates"]["query_latency_pass"] is False
    assert res["gates"]["stage1_pass"] is False


def test_counterexample_uncommitted_9k_1135ms_fails():
    report = _healthy_report()
    report["scenarios"][4]["variants"]["CAND"] = _variant(1135.750, 49000)
    res = evaluate_stage1_report(report, variant="CAND")
    assert res["gates"]["uncommitted_rows_pass"] is False
    assert res["gates"]["index_access_cost_pass"] is False
    assert res["gates"]["stage1_pass"] is False


def test_counterexample_sawtooth_growth_2_96ms_to_183_57ms_fails():
    report = _healthy_report()
    report["chunked_sawtooth"][0]["variants"]["CAND"] = _variant(2.961, 1500)
    report["chunked_sawtooth"][1]["variants"]["CAND"] = _variant(183.568, 11604)
    res = evaluate_stage1_report(report, variant="CAND")
    assert res["gates"]["scale_growth_pass"] is False
    assert res["gates"]["nonmonotonic_miss_pass"] is False
    assert res["gates"]["stage1_pass"] is False


def test_temp_spill_or_equivalence_mismatch_fails_closed():
    report = _healthy_report()
    report["scenarios"][0]["variants"]["CAND"] = _variant(12.0, 1500, temp=632)
    res = evaluate_stage1_report(report, variant="CAND")
    assert res["gates"]["temp_spill_pass"] is False
    assert res["gates"]["stage1_pass"] is False

    report2 = _healthy_report()
    report2["multi_key_equivalence"][0]["output_equivalent_all_three"] = False
    res2 = evaluate_stage1_report(report2, variant="CAND")
    assert res2["gates"]["output_equivalence_pass"] is False
    assert res2["gates"]["stage1_pass"] is False
