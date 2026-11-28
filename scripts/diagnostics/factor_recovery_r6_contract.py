"""R6 diagnostic contract/streaming fixture; stdlib only, no settings or connections."""

import hashlib
import json
import math
import re
from datetime import date, timedelta
from uuid import UUID

VERSION = "factor-recovery-r6.v1"
HEAD = "45ff428d0e09b7adc5e7e1ed18a89ef35fa2f908"
# Separate namespace: these do not replace biz04 S1-S4 or formal capacity levels.
TIERS = {"S1": (50, 20, 900), "S2": (150, 60, 1800),
         "S3": (752, 120, 3600), "S4": (2165, 250, 7200)}
MARKER = "ade80f15-7978-43d5-8079-b944f95dffad"
SYSTEM_ID = "7708940558694703150"
MEMORY = 3 * 1024**3
DISK_FLOOR = 8 * 1024**3
TARGET = date(2025, 1, 1)
FROZEN = "2024-01-01T00:00:00+00:00"
INDICES = ("000001.SH", "000300.SH", "000852.SH")
TABLES = ("trade_calendar", "stock_basic", "sector", "sector_member", "stock_daily",
          "stock_adj_factor", "stock_daily_basic", "stock_limit_daily", "index_daily",
          "stock_suspend_daily", "data_quality_daily")
SCENARIOS = ("publish", "cancel", "failure", "gap", "interrupt")


def require(condition, code):
    if not condition:
        raise ValueError(code)


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"),
                      allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def calendar(tier):
    require(type(tier) is str and tier in TIERS, "R6_TIER_INVALID")
    count = TIERS[tier][1]
    warmup = []
    day = TARGET - timedelta(days=1)
    while len(warmup) < 250:
        if day.weekday() < 5:
            warmup.append(day)
        day -= timedelta(days=1)
    # Preserve 430-day FactorService lookback even for the first warmup chunk.
    first = min(warmup) - timedelta(days=430)
    targets = []
    day = TARGET
    while len(targets) < count:
        if day.weekday() < 5:
            targets.append(day)
        day += timedelta(days=1)
    days = tuple(first + timedelta(days=i) for i in range((targets[-1] - first).days + 1))
    return days, tuple(d for d in days if d.weekday() < 5), tuple(targets)


def config(tier):
    days, opens, targets = calendar(tier)
    stocks, sessions, budget = TIERS[tier]
    return dict(version=VERSION, tier=tier, seed=0, stocks=stocks, target_sessions=sessions,
                warmup_sessions=250, lookback_calendar_days=430,
                nominal_symbol_days=stocks * (250 + sessions),
                loaded_symbol_days=stocks * len(opens), support_sessions=len(opens)-250-sessions,
                calendar="synthetic-weekdays.v1-not-exchange", first=days[0].isoformat(),
                start=targets[0].isoformat(), end=targets[-1].isoformat(),
                seconds=budget, cpu=2, memory=MEMORY)


def rows(tier, table, scenario="publish"):
    require(table in TABLES and scenario in SCENARIOS, "R6_FIXTURE_INVALID")
    cfg = config(tier)
    days, opens, targets = calendar(tier)
    n = cfg["stocks"]
    if table == "trade_calendar":
        for day in days:
            yield dict(cal_date=day.isoformat(), is_open=day.weekday() < 5, exchange="SSE")
    elif table == "sector":
        yield dict(sector_id=101, source="SW", source_code="R6", name="synthetic", level="L1")
    elif table in ("stock_basic", "sector_member"):
        for i in range(1, n + 1):
            code = f"{i:06d}.SZ"
            if table == "stock_basic":
                yield dict(ts_code=code, name="synthetic", list_status="L", exchange="SZSE",
                           list_date=days[0].isoformat(), updated_at=FROZEN)
            else:
                yield dict(sector_id=101, ts_code=code, valid_from=days[0].isoformat())
    elif table == "stock_suspend_daily":
        yield dict(trade_date=targets[1].isoformat(), ts_code="000001.SZ", suspend_type="S",
                   created_at=FROZEN, updated_at=FROZEN)
    elif table == "data_quality_daily":
        for day in opens:
            for dataset in ("stock_st", "suspend_d"):
                yield dict(trade_date=day.isoformat(), dataset=dataset, status="PASS",
                           expected_rows=0 if dataset == "stock_st" or day != targets[1] else 1,
                           actual_rows=0 if dataset == "stock_st" or day != targets[1] else 1,
                           checked_at=FROZEN)
    else:
        for index, day in enumerate(opens):
            for i in range(1, (len(INDICES) if table == "index_daily" else n) + 1):
                if scenario == "gap" and table == "stock_daily" and day == targets[0]:
                    continue  # Deliberate ERROR fixture, never timed as a successful run.
                row = dict(trade_date=day.isoformat(), ts_code=(INDICES[i-1]
                           if table == "index_daily" else f"{i:06d}.SZ"))
                price = (2000 + (i * 13 + index * 3) % 500) / 100
                if table in ("stock_daily", "index_daily"):
                    row.update(open=price, high=price+0.2, low=price-0.2, close=price,
                               pre_close=price, pct_chg=0, vol=100000, amount=100000000)
                    if table == "stock_daily":
                        row["source_updated_at"] = FROZEN
                elif table == "stock_adj_factor":
                    row["adj_factor"] = 1
                elif table == "stock_daily_basic":
                    row.update(close=price, total_mv=1000000, circ_mv=1000000,
                               turnover_rate=None)  # Explicit nullable source fact, not zero.
                else:
                    row.update(pre_close=price, up_limit=price*1.1, down_limit=price*0.9,
                               created_at=FROZEN, updated_at=FROZEN)
                yield row


def fixture_identity(tier, scenario):
    tables = {}
    for table in TABLES:
        h, count = hashlib.sha256(), 0
        for row in rows(tier, table, scenario):
            h.update(canonical(row) + b"\n")
            count += 1
        tables[table] = dict(rows=count, sha256=h.hexdigest())
    value = dict(config=config(tier), scenario=scenario, tables=tables)
    return {**value, "sha256": digest(value)}


def schedule(tier):
    config(tier)
    return [(round_, version) for round_ in (1, 2, 3)
            for version in (("baseline", "r5") if round_ % 2 else ("r5", "baseline"))]


def validate_admission(value, tier):
    """Inspect evidence is supplied by independent reviewer, never self-attested PASS."""
    cfg = config(tier)
    require(type(value) is dict and set(value) == {
        "tier", "head", "marker", "system_identifier", "network", "internal", "pg", "app",
        "free_disk_bytes", "reviewed_previous_tier", "source_sha256", "inspect_sha256",
    }, "R6_ADMISSION_FIELDS")
    require(value["tier"] == tier and value["head"] == HEAD and value["marker"] == MARKER
            and value["system_identifier"] == SYSTEM_ID, "R6_IDENTITY")
    require(value["network"] == "ssh-stock-factor-recovery-net-20261117-01"
            and value["internal"] is True, "R6_NETWORK")
    for role in ("pg", "app"):
        c = value[role]
        require(type(c) is dict and set(c) == {
            "id", "image_id", "repo_digest", "cpu", "memory", "host_ports", "restart",
            "root_readonly", "workspace_readonly", "secret_readonly", "evidence_writable",
            "network_mode", "name",
        }, "R6_CONTAINER_FIELDS")
        require(re.fullmatch(r"[0-9a-f]{64}", c["id"]) is not None
                and re.fullmatch(r"sha256:[0-9a-f]{64}", c["image_id"]) is not None
                and (c["repo_digest"] is None or re.fullmatch(
                    r"[^\s]+@sha256:[0-9a-f]{64}", c["repo_digest"]) is not None),
                "R6_IMAGE_IDENTITY")
        require(type(c["cpu"]) is int and c["cpu"] == cfg["cpu"]
                and type(c["memory"]) is int and c["memory"] == MEMORY
                and c["host_ports"] == [] and c["restart"] == "no"
                and c["secret_readonly"] is True, "R6_RESOURCES")
    require(value["pg"]["name"] == "ssh-stock-factor-recovery-pg17-20261117-01"
            and value["app"]["name"] == "ssh-stock-factor-recovery-app-20261117-02"
            and value["pg"]["network_mode"] == value["network"]
            and value["app"]["network_mode"] == "container:" + value["pg"]["id"]
            and all(value["app"][k] is True for k in (
                "root_readonly", "workspace_readonly", "evidence_writable")), "R6_MOUNTS")
    require(type(value["free_disk_bytes"]) is int and value["free_disk_bytes"] >= DISK_FLOOR,
            "R6_DISK")
    previous = None if tier == "S1" else "S" + str(int(tier[1])-1)
    require(value["reviewed_previous_tier"] == previous, "R6_STAGE_REVIEW")
    require(type(value["source_sha256"]) is dict and value["source_sha256"]
            and all(re.fullmatch(r"[0-9a-f]{64}", h) for h in value["source_sha256"].values())
            and re.fullmatch(r"[0-9a-f]{64}", value["inspect_sha256"]), "R6_SOURCE_MANIFEST")


def compare_outputs(left, right):
    # No float tolerance for JSON-only optimization; only explicit generated metadata excluded.
    require(left == right, "R6_OUTPUT_DIVERGENCE")


def validate_exit(proof, process_exists):
    require(type(proof) is dict and set(proof) == {"claim", "exit_code", "owned_pid"}
            and type(proof["exit_code"]) is int and proof["exit_code"] == 86,
            "R6_EXIT_PROOF")
    claim = proof["claim"]
    require(type(claim) is dict and set(claim) == {
        "database", "job_id", "worker", "token", "pid", "before"}, "R6_EXIT_CLAIM")
    require(type(proof["owned_pid"]) is int and proof["owned_pid"] > 0
            and proof["owned_pid"] == claim["pid"] and process_exists is False,
            "R6_EXECUTOR_NOT_CONFIRMED")
    require(re.fullmatch(r"r6_[0-9a-f]{32}_test", claim["database"])
            and claim["worker"] == "r6-synthetic", "R6_OWNED_DB_NAME")
    UUID(claim["job_id"])
    UUID(claim["token"])


def validate_metrics(metrics, seconds):
    require(set(metrics) == {"wall_seconds", "cpu_seconds", "peak_rss_bytes", "sql_count",
                             "sql_seconds", "db_bytes", "io_read_bytes", "io_write_bytes"},
            "R6_METRICS_FIELDS")
    require(all(type(v) in (int, float) and math.isfinite(v) and v >= 0
                for v in metrics.values()), "R6_METRICS_INVALID")
    require(metrics["wall_seconds"] < seconds and metrics["peak_rss_bytes"] < MEMORY,
            "R6_BUDGET_EXCEEDED")
