"""Automated Stage-1 SQL performance gate evaluator for FACTOR-07-R2.

Evaluates candidate SQL verification reports against BOTH correctness/plan invariants
AND quantitative latency, buffer-hit, and scale-growth thresholds so that a variant
using the right index name while scanning hundreds of thousands of leaf blocks can
NEVER be marked stage1_pass=True.
"""

from __future__ import annotations

import statistics
from typing import Any

# Frozen quantitative thresholds from BIZ-PERF-FACTOR-07-R2 Section 8.2
MAX_MEDIAN_LATENCY_MS = 20.0
MAX_WORST_LATENCY_MS = 50.0
MAX_CANDIDATE_SHARED_HITS = 5000
MAX_SCALE_GROWTH_RATIO = 2.0
MAX_SAWTOOTH_GROWTH_RATIO = 2.0
MAX_TEMP_WRITTEN_BLOCKS = 0


def _candidate_hits(variant_data: dict[str, Any]) -> int:
    nodes = variant_data.get("candidate_scan_nodes") or []
    if nodes:
        return sum(int(n.get("shared_hit_blocks", 0) or 0) for n in nodes)
    return int(variant_data.get("root_shared_hit_blocks", 0) or 0)


def _candidate_read_blocks(variant_data: dict[str, Any]) -> int:
    nodes = variant_data.get("candidate_scan_nodes") or []
    if nodes:
        return sum(int(n.get("shared_read_blocks", 0) or 0) for n in nodes)
    return int(variant_data.get("root_shared_read_blocks", 0) or 0)


def _exec_ms(variant_data: dict[str, Any]) -> float:
    if "median_execution_time_ms" in variant_data:
        return float(variant_data["median_execution_time_ms"])
    return float(variant_data.get("execution_time_ms", 0.0))


def _worst_ms(variant_data: dict[str, Any]) -> float:
    if "worst_execution_time_ms" in variant_data:
        return float(variant_data["worst_execution_time_ms"])
    return float(variant_data.get("execution_time_ms", 0.0))


def _is_key_stress_scenario(name: str) -> bool:
    low = name.lower()
    return any(
        tok in low
        for tok in (
            "47k", "100k", "9k", "uncommitted", "sawtooth", "nonmonotonic", "mixed", "stale",
        )
    )


def evaluate_stage1_report(
    report: dict[str, Any],
    *,
    variant: str = "ROW_COMPARE",
) -> dict[str, Any]:
    """Evaluate all 9 required gates for a SQL variant in a Stage-1 verification report."""
    scenarios = list(report.get("scenarios") or [])
    sawtooth = list(report.get("chunked_sawtooth") or [])
    equiv = list(report.get("multi_key_equivalence") or [])
    all_items = scenarios + sawtooth + equiv

    failures: list[dict[str, Any]] = []

    # 1. Output equivalence across all scenarios
    equiv_bad = []
    for item in all_items:
        eq_ok = item.get("output_equivalent_all_three")
        if eq_ok is None:
            key = f"output_equivalent_off_{variant.lower()}"
            eq_ok = item.get(key, item.get("output_equivalent"))
        if eq_ok is not True:
            equiv_bad.append(item.get("scenario"))
    output_equivalence_pass = len(equiv_bad) == 0 and len(all_items) > 0
    if not output_equivalence_pass:
        failures.append({"gate": "output_equivalence_pass", "scenarios": equiv_bad})

    # 2. Temp spill gate (0 temp written blocks across all scenarios)
    temp_bad = []
    for item in all_items:
        vdata = (item.get("variants") or {}).get(variant)
        if not vdata:
            continue
        tw = int(vdata.get("root_temp_written_blocks", 0) or 0)
        if tw > MAX_TEMP_WRITTEN_BLOCKS:
            temp_bad.append({"scenario": item.get("scenario"), "temp_written_blocks": tw})
    temp_spill_pass = len(temp_bad) == 0
    if not temp_spill_pass:
        failures.append({"gate": "temp_spill_pass", "details": temp_bad})

    # 3. Index access cost gate (candidate shared_hit + shared_read <= 5000 blocks)
    cost_bad = []
    for item in scenarios + sawtooth:
        vdata = (item.get("variants") or {}).get(variant)
        if not vdata:
            continue
        hits = _candidate_hits(vdata) + _candidate_read_blocks(vdata)
        if hits > MAX_CANDIDATE_SHARED_HITS:
            cost_bad.append({"scenario": item.get("scenario"), "candidate_blocks": hits})
    index_access_cost_pass = len(cost_bad) == 0
    if not index_access_cost_pass:
        failures.append({"gate": "index_access_cost_pass", "details": cost_bad})

    # 4. Query latency gate (median <= 20ms, worst <= 50ms on key stress scenarios)
    latency_bad = []
    stress_medians = []
    for item in scenarios + sawtooth:
        sc = str(item.get("scenario", ""))
        vdata = (item.get("variants") or {}).get(variant)
        if not vdata:
            continue
        med = _exec_ms(vdata)
        worst = _worst_ms(vdata)
        if _is_key_stress_scenario(sc):
            stress_medians.append(med)
            if med > MAX_MEDIAN_LATENCY_MS or worst > MAX_WORST_LATENCY_MS:
                latency_bad.append({
                    "scenario": sc,
                    "median_ms": round(med, 3),
                    "worst_ms": round(worst, 3),
                })
    overall_stress_median = round(statistics.median(stress_medians), 3) if stress_medians else 0.0
    query_latency_pass = len(latency_bad) == 0 and overall_stress_median <= MAX_MEDIAN_LATENCY_MS
    if not query_latency_pass:
        failures.append({"gate": "query_latency_pass", "details": latency_bad})

    # 5. Non-monotonic miss gate
    nm_bad = []
    for item in scenarios + sawtooth:
        sc = str(item.get("scenario", ""))
        if "nonmonotonic" not in sc.lower() and "sawtooth" not in sc.lower():
            continue
        vdata = (item.get("variants") or {}).get(variant)
        if not vdata:
            continue
        hits = _candidate_hits(vdata) + _candidate_read_blocks(vdata)
        if (
            _exec_ms(vdata) > MAX_MEDIAN_LATENCY_MS
            or _worst_ms(vdata) > MAX_WORST_LATENCY_MS
            or hits > MAX_CANDIDATE_SHARED_HITS
        ):
            nm_bad.append({"scenario": sc, "ms": round(_exec_ms(vdata), 3), "blocks": hits})
    nonmonotonic_miss_pass = len(nm_bad) == 0
    if not nonmonotonic_miss_pass:
        failures.append({"gate": "nonmonotonic_miss_pass", "details": nm_bad})

    # 6. Uncommitted rows gate (9K uncommitted)
    unc_bad = []
    for item in scenarios:
        sc = str(item.get("scenario", ""))
        if "uncommitted" not in sc.lower() and "9k" not in sc.lower():
            continue
        vdata = (item.get("variants") or {}).get(variant)
        if not vdata:
            continue
        hits = _candidate_hits(vdata) + _candidate_read_blocks(vdata)
        if (
            _exec_ms(vdata) > MAX_MEDIAN_LATENCY_MS
            or _worst_ms(vdata) > MAX_WORST_LATENCY_MS
            or hits > MAX_CANDIDATE_SHARED_HITS
        ):
            unc_bad.append({"scenario": sc, "ms": round(_exec_ms(vdata), 3), "blocks": hits})
    uncommitted_rows_pass = len(unc_bad) == 0
    if not uncommitted_rows_pass:
        failures.append({"gate": "uncommitted_rows_pass", "details": unc_bad})

    # 7. Mixed hit gate
    mixed_bad = []
    for item in scenarios:
        sc = str(item.get("scenario", ""))
        if "mixed" not in sc.lower() and "50pct" not in sc.lower():
            continue
        vdata = (item.get("variants") or {}).get(variant)
        if not vdata:
            continue
        hits = _candidate_hits(vdata) + _candidate_read_blocks(vdata)
        if (
            _exec_ms(vdata) > MAX_MEDIAN_LATENCY_MS
            or _worst_ms(vdata) > MAX_WORST_LATENCY_MS
            or hits > MAX_CANDIDATE_SHARED_HITS
        ):
            mixed_bad.append({"scenario": sc, "ms": round(_exec_ms(vdata), 3), "blocks": hits})
    mixed_hit_pass = len(mixed_bad) == 0
    if not mixed_hit_pass:
        failures.append({"gate": "mixed_hit_pass", "details": mixed_bad})

    # 8. Scale growth gate:
    #   (a) Sawtooth batch1 -> last batch block/latency growth <= 2x (and blocks <= 5000)
    #   (b) 47K -> 100K block growth <= 2x (when 100K scenarios are present)
    growth_bad = []
    if len(sawtooth) >= 2:
        first_v = (sawtooth[0].get("variants") or {}).get(variant)
        last_v = (sawtooth[-1].get("variants") or {}).get(variant)
        if first_v and last_v:
            b1 = max(1, _candidate_hits(first_v) + _candidate_read_blocks(first_v))
            bn = _candidate_hits(last_v) + _candidate_read_blocks(last_v)
            t1 = max(0.1, _exec_ms(first_v))
            tn = _exec_ms(last_v)
            if (
                (bn / b1) > MAX_SCALE_GROWTH_RATIO
                or (tn / t1) > MAX_SAWTOOTH_GROWTH_RATIO
                and tn > MAX_MEDIAN_LATENCY_MS
            ):
                growth_bad.append({
                    "check": "sawtooth_batch1_to_last",
                    "blocks_ratio": round(bn / b1, 2),
                    "latency_ratio": round(tn / t1, 2),
                    "first_ms": round(t1, 3),
                    "last_ms": round(tn, 3),
                    "first_blocks": b1,
                    "last_blocks": bn,
                })
    # 47K -> 100K check if both exist
    s47 = [
        _candidate_hits(v) + _candidate_read_blocks(v)
        for it in scenarios
        if (v := (it.get("variants") or {}).get(variant))
        and "47k" in str(it.get("scenario", "")).lower()
        and "nonmonotonic" in str(it.get("scenario", "")).lower()
    ]
    s100 = [
        _candidate_hits(v) + _candidate_read_blocks(v)
        for it in scenarios
        if (v := (it.get("variants") or {}).get(variant))
        and "100k" in str(it.get("scenario", "")).lower()
        and "nonmonotonic" in str(it.get("scenario", "")).lower()
    ]
    if s47 and s100:
        b47 = max(1, max(s47))
        b100 = max(s100)
        if (b100 / b47) > MAX_SCALE_GROWTH_RATIO or b100 > MAX_CANDIDATE_SHARED_HITS:
            growth_bad.append({
                "check": "47k_to_100k_nonmonotonic",
                "blocks_47k": b47,
                "blocks_100k": b100,
                "ratio": round(b100 / b47, 2),
            })
    scale_growth_pass = len(growth_bad) == 0
    if not scale_growth_pass:
        failures.append({"gate": "scale_growth_pass", "details": growth_bad})

    # 9. Final composite verdict
    stage1_pass = all([
        output_equivalence_pass,
        index_access_cost_pass,
        nonmonotonic_miss_pass,
        uncommitted_rows_pass,
        mixed_hit_pass,
        scale_growth_pass,
        query_latency_pass,
        temp_spill_pass,
    ])

    return {
        "variant": variant,
        "thresholds": {
            "max_median_latency_ms": MAX_MEDIAN_LATENCY_MS,
            "max_worst_latency_ms": MAX_WORST_LATENCY_MS,
            "max_candidate_shared_hits": MAX_CANDIDATE_SHARED_HITS,
            "max_scale_growth_ratio": MAX_SCALE_GROWTH_RATIO,
            "max_temp_written_blocks": MAX_TEMP_WRITTEN_BLOCKS,
        },
        "gates": {
            "output_equivalence_pass": output_equivalence_pass,
            "index_access_cost_pass": index_access_cost_pass,
            "nonmonotonic_miss_pass": nonmonotonic_miss_pass,
            "uncommitted_rows_pass": uncommitted_rows_pass,
            "mixed_hit_pass": mixed_hit_pass,
            "scale_growth_pass": scale_growth_pass,
            "query_latency_pass": query_latency_pass,
            "temp_spill_pass": temp_spill_pass,
            "stage1_pass": stage1_pass,
        },
        "stress_median_ms": overall_stress_median,
        "failure_count": len(failures),
        "failures": failures,
    }
