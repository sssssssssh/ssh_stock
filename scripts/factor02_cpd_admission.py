"""Read-only CP-D evidence comparison; never an issuer or business entry point.

Caller-supplied observations are not authenticated runtime evidence. A fixture
match is not READY_FOR_OWNER_AUTH, ADMITTED, or permission to call collect().
The production image approval is deliberately absent pending independent review.
No Docker, database, network, lease writes, or business imports occur here.
"""

import argparse
import ast
import hashlib
import json
import math
import re
import stat
import subprocess
import time
from pathlib import Path
from uuid import UUID

BUSINESS_SHA = "4f78d02035c55c33bba5f46cbf16a154c1b2ff87"
HISTORICAL_EXECUTOR_SHA256 = "bc09e383722c7a9b3b3909c711964468153774fb54bcefeb24b0498aa3a36fa7"
MIGRATION_HEAD = "0058_data_publication"
HISTORICAL_PINNED_SOURCES = {
    "scripts/factor02_supervisor.py":
        "298df42f93556eb60b725974598728e02196f9cd8c3a1b6e6749d7d57a1ba645",
    "scripts/factor02_measurement.py":
        "c3c0e620825c8cdd0e0ab822687f89b6be65044e97166adf05eb2d60b61319e2",
    "scripts/business_recalc_measure.py": HISTORICAL_EXECUTOR_SHA256,
}
SOURCE_CONTRACT_VERSION = 'factor02.measurement-sources.v26'
EXECUTOR_SHA256 = '7789532785e51b8ec4c7f9315bb30f73f0dc8ea8db82f6674816b13a6f2b3d12'
HISTORICAL_V2_PINNED_SOURCES = {
    "scripts/factor02_measurement.py":
        "a50de7e9254bf217e3bc85c197dd01e383caaacfebc0f586dad00b008c67d63b",
    "scripts/factor02_supervisor.py":
        "3128200d890c9e1d0fd1194d59ecdc904939ccb6cc64789b8b1ce050baee7143",
    "scripts/business_recalc_measure.py":
        "bad85aa8902db4a3bfb2d6058b2b099ad6ad0915c3e82f534bc233e72311b2a2",
    "scripts/factor02_runtime_contract.py":
        "fe2a1b6b75c55a95018d50d3af6b020eed6a63ea30a21fe2fa57cd0c6d86cc5d",
    "scripts/business_sql_snapshot.py":
        "04c2807b8de90f862df15b6db740b9c13e4c0f6c6427c89778fe562528af2593",
    "scripts/v14_test_database.py":
        "5a7edc5707b5b21a97e711d043dbcff082739699376be88955f74c6c3625f1ca",
}
HISTORICAL_V3_PINNED_SOURCES = {
    'scripts/factor02_measurement.py':
        'c8ae6bf59f73fed976e6fb512cec1c9706583f446d2bd670f67d54dbd220ae18',
    'scripts/factor02_supervisor.py':
        '1b4d23eacacba588c537cfce78b057521ff321eaa76772c38352aef4a652eb5a',
    'scripts/business_recalc_measure.py':
        '57df892f77eae2794b60aff2a973f50260701d87f1d86e61d7f0c67b896bca61',
    'scripts/factor02_runtime_contract.py':
        '6e44c05cbae310c73faa7c24a6d536ae553b440f4c7c8728ee9e436177e0a7a6',
    'scripts/business_sql_snapshot.py':
        '04c2807b8de90f862df15b6db740b9c13e4c0f6c6427c89778fe562528af2593',
    'scripts/v14_test_database.py':
        '5a7edc5707b5b21a97e711d043dbcff082739699376be88955f74c6c3625f1ca',
    'scripts/factor02_wave_launcher.py':
        '6243bea9b254e1c780802296235c6fbdcf4071ede7df7b738b5ce12a1c74a999',
}
HISTORICAL_V4_PINNED_SOURCES = {
    'scripts/factor02_measurement.py':
        'c8ae6bf59f73fed976e6fb512cec1c9706583f446d2bd670f67d54dbd220ae18',
    'scripts/factor02_supervisor.py':
        'd21d6db0919c83ea88ba84ad104525cf4dcd5b0125506dda0ebd0ab447ed1234',
    'scripts/business_recalc_measure.py':
        '57df892f77eae2794b60aff2a973f50260701d87f1d86e61d7f0c67b896bca61',
    'scripts/factor02_runtime_contract.py':
        '6e44c05cbae310c73faa7c24a6d536ae553b440f4c7c8728ee9e436177e0a7a6',
    'scripts/business_sql_snapshot.py':
        '04c2807b8de90f862df15b6db740b9c13e4c0f6c6427c89778fe562528af2593',
    'scripts/v14_test_database.py':
        '5a7edc5707b5b21a97e711d043dbcff082739699376be88955f74c6c3625f1ca',
    'scripts/factor02_wave_launcher.py':
        '3c1fe390a74c9588a065b1736c8ef053e4ecf0191cb7e3a25c9abab9c75d9838',
}
HISTORICAL_V5_PINNED_SOURCES = {
    'scripts/factor02_measurement.py':
        'c8ae6bf59f73fed976e6fb512cec1c9706583f446d2bd670f67d54dbd220ae18',
    'scripts/factor02_supervisor.py':
        'b72fcc5ff68828099fdaa8d85c10833957c28c24ed40492f53ba7bd1be8a2257',
    'scripts/business_recalc_measure.py':
        '57df892f77eae2794b60aff2a973f50260701d87f1d86e61d7f0c67b896bca61',
    'scripts/factor02_runtime_contract.py':
        '6e44c05cbae310c73faa7c24a6d536ae553b440f4c7c8728ee9e436177e0a7a6',
    'scripts/business_sql_snapshot.py':
        '04c2807b8de90f862df15b6db740b9c13e4c0f6c6427c89778fe562528af2593',
    'scripts/v14_test_database.py':
        '5a7edc5707b5b21a97e711d043dbcff082739699376be88955f74c6c3625f1ca',
    'scripts/factor02_wave_launcher.py':
        '2bca220921c0c96f5d621fb6e56939c0fc6d03174cb740a77b33f6a55904d271',
}
HISTORICAL_V6_PINNED_SOURCES = {
    'scripts/factor02_measurement.py':
        'c8ae6bf59f73fed976e6fb512cec1c9706583f446d2bd670f67d54dbd220ae18',
    'scripts/factor02_supervisor.py':
        '04a2418984a41c4af8321a14dc7f5b1f6808db631c7a57c4c18ce08b8a777523',
    'scripts/business_recalc_measure.py':
        '57df892f77eae2794b60aff2a973f50260701d87f1d86e61d7f0c67b896bca61',
    'scripts/factor02_runtime_contract.py':
        '6e44c05cbae310c73faa7c24a6d536ae553b440f4c7c8728ee9e436177e0a7a6',
    'scripts/business_sql_snapshot.py':
        '04c2807b8de90f862df15b6db740b9c13e4c0f6c6427c89778fe562528af2593',
    'scripts/v14_test_database.py':
        '5a7edc5707b5b21a97e711d043dbcff082739699376be88955f74c6c3625f1ca',
    'scripts/factor02_wave_launcher.py':
        '1f8d599a58277e4283051581f2214c6d14cbf6f5a203c541967ab974d59985ee',
}

HISTORICAL_V7_PINNED_SOURCES = {
    'scripts/factor02_measurement.py':
        'c8ae6bf59f73fed976e6fb512cec1c9706583f446d2bd670f67d54dbd220ae18',
    'scripts/factor02_supervisor.py':
        '04a2418984a41c4af8321a14dc7f5b1f6808db631c7a57c4c18ce08b8a777523',
    'scripts/business_recalc_measure.py':
        '57df892f77eae2794b60aff2a973f50260701d87f1d86e61d7f0c67b896bca61',
    'scripts/factor02_runtime_contract.py':
        'ef5b56a81c630aa461226f088b5acbb39198e4026fd6c6d3a75125426cb916c6',
    'scripts/business_sql_snapshot.py':
        '04c2807b8de90f862df15b6db740b9c13e4c0f6c6427c89778fe562528af2593',
    'scripts/v14_test_database.py':
        '5a7edc5707b5b21a97e711d043dbcff082739699376be88955f74c6c3625f1ca',
    'scripts/factor02_wave_launcher.py':
        'afcb206e1934dcdb669e96b9bf51ffaa654da8756d9a0977c52eee856372e9da',
}

HISTORICAL_V8_PINNED_SOURCES = {
    'scripts/factor02_measurement.py':
        'c8ae6bf59f73fed976e6fb512cec1c9706583f446d2bd670f67d54dbd220ae18',
    'scripts/factor02_supervisor.py':
        'a5c107dcad0ee55a1476f06f29acce4af44d1e4aac25382d4a3c23497f44f4bd',
    'scripts/business_recalc_measure.py':
        '57df892f77eae2794b60aff2a973f50260701d87f1d86e61d7f0c67b896bca61',
    'scripts/factor02_runtime_contract.py':
        '511b515ee06ad9c87adbc26e358ca061eddc412f5dbba5e07573e6ce416c2bb1',
    'scripts/business_sql_snapshot.py':
        '04c2807b8de90f862df15b6db740b9c13e4c0f6c6427c89778fe562528af2593',
    'scripts/v14_test_database.py':
        '5a7edc5707b5b21a97e711d043dbcff082739699376be88955f74c6c3625f1ca',
    'scripts/factor02_wave_launcher.py':
        '18394ec00c0fc0d19ab1108b7f757b3703a94b6df67286e825c26cb5157cd7c8',
}

HISTORICAL_V9_PINNED_SOURCES = {
    'scripts/factor02_measurement.py':
        'c8ae6bf59f73fed976e6fb512cec1c9706583f446d2bd670f67d54dbd220ae18',
    'scripts/factor02_supervisor.py':
        'a5c107dcad0ee55a1476f06f29acce4af44d1e4aac25382d4a3c23497f44f4bd',
    'scripts/business_recalc_measure.py':
        '57df892f77eae2794b60aff2a973f50260701d87f1d86e61d7f0c67b896bca61',
    'scripts/factor02_runtime_contract.py':
        'ef5b56a81c630aa461226f088b5acbb39198e4026fd6c6d3a75125426cb916c6',
    'scripts/business_sql_snapshot.py':
        '04c2807b8de90f862df15b6db740b9c13e4c0f6c6427c89778fe562528af2593',
    'scripts/v14_test_database.py':
        '5a7edc5707b5b21a97e711d043dbcff082739699376be88955f74c6c3625f1ca',
    'scripts/factor02_wave_launcher.py':
        '82a8f54757d42d45945a837e6a9c319f7b323aff19faeacd5bc2985744694da0',
}

HISTORICAL_V10_PINNED_SOURCES = {
    "scripts/factor02_measurement.py":
        "c8ae6bf59f73fed976e6fb512cec1c9706583f446d2bd670f67d54dbd220ae18",
    "scripts/factor02_supervisor.py":
        "a5c107dcad0ee55a1476f06f29acce4af44d1e4aac25382d4a3c23497f44f4bd",
    "scripts/business_recalc_measure.py":
        "57df892f77eae2794b60aff2a973f50260701d87f1d86e61d7f0c67b896bca61",
    "scripts/factor02_runtime_contract.py":
        "ef5b56a81c630aa461226f088b5acbb39198e4026fd6c6d3a75125426cb916c6",
    "scripts/business_sql_snapshot.py":
        "04c2807b8de90f862df15b6db740b9c13e4c0f6c6427c89778fe562528af2593",
    "scripts/v14_test_database.py":
        "5a7edc5707b5b21a97e711d043dbcff082739699376be88955f74c6c3625f1ca",
    "scripts/factor02_wave_launcher.py":
        "5fb811db12751ba0740017df9d3ca107fb8e17713e0f29ba2a8a0ea531793a54"
}

HISTORICAL_V12_PINNED_SOURCES = {
    'scripts/factor02_measurement.py':
        '74d482c1e2668023fe6f6154e5f64a8653a3cf3304c6909dfd7ead792e240464',
    'scripts/factor02_supervisor.py':
        'a5c107dcad0ee55a1476f06f29acce4af44d1e4aac25382d4a3c23497f44f4bd',
    'scripts/business_recalc_measure.py':
        '57df892f77eae2794b60aff2a973f50260701d87f1d86e61d7f0c67b896bca61',
    'scripts/factor02_runtime_contract.py':
        'eda4655cb7bfa097125154de9c17edde5e8d4c9a4ea25377479eb07c83794633',
    'scripts/business_sql_snapshot.py':
        '04c2807b8de90f862df15b6db740b9c13e4c0f6c6427c89778fe562528af2593',
    'scripts/v14_test_database.py':
        '5a7edc5707b5b21a97e711d043dbcff082739699376be88955f74c6c3625f1ca',
    'scripts/factor02_wave_launcher.py':
        'c7f75b52cf17e823749411aba832cde07cf25bb724acc9a4881386ceb304127b',
}

HISTORICAL_V13_PINNED_SOURCES = {
    'scripts/factor02_measurement.py':
        '19c715e6b46e9ecdcece1553fdf661e97fb0050bc52bd070b0444f9ffa4ebbbb',
    'scripts/factor02_supervisor.py':
        'a5c107dcad0ee55a1476f06f29acce4af44d1e4aac25382d4a3c23497f44f4bd',
    'scripts/business_recalc_measure.py':
        '76c4bc5af995451e511ef3662bc85cd0d580935c7a30452b4da9a9869308137e',
    'scripts/factor02_runtime_contract.py':
        '9e3a584147dd0199b426be5271c4d3fc724c9910065ee772047a37eaa179be6c',
    'scripts/business_sql_snapshot.py':
        '04c2807b8de90f862df15b6db740b9c13e4c0f6c6427c89778fe562528af2593',
    'scripts/v14_test_database.py':
        '5a7edc5707b5b21a97e711d043dbcff082739699376be88955f74c6c3625f1ca',
    'scripts/factor02_wave_launcher.py':
        '4d35d916bfb7e0d2327301e905ebcc4a14c948fc5a68194adf59bde2f1260423',
}
PINNED_SOURCES = {
    'scripts/factor02_measurement.py':
        '73bf2455a103731464f5880aa1777c581ba4299a9bbc737c1e90aaceb53fe935',
    'scripts/factor02_supervisor.py':
        '43f6f08a0ab94a5b352ec836eb99ce7e3bae467928fdeef68519a87b8941f9b3',
    'scripts/business_recalc_measure.py':
        '7789532785e51b8ec4c7f9315bb30f73f0dc8ea8db82f6674816b13a6f2b3d12',
    'scripts/factor02_runtime_contract.py':
        '4b8363bab90edd338f733c3fcb80cd27c49481cd50146b09c76040729833302a',
    'scripts/business_sql_snapshot.py':
        '04c2807b8de90f862df15b6db740b9c13e4c0f6c6427c89778fe562528af2593',
    'scripts/v14_test_database.py':
        '5a7edc5707b5b21a97e711d043dbcff082739699376be88955f74c6c3625f1ca',
    'scripts/factor02_wave_launcher.py':
        '7b3214c60a82184df96fbe504e20178242ded8b992cc746d527e91719bec7f4c',
    'scripts/factor02_runner.py':
        'ddd0250ae484aa9831d335bd38e958d5f51fa1eb1276e595ad345c8a777e7d93',
}


# Task-specified candidate image IDs, not an invented operational approval.
TASK_IMAGE_CANDIDATES = {
    "APP": "sha256:449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696",
    "PG": "sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536",
}
APPROVED_IMAGE_ALLOWLIST = None
COLLECT_FIELDS = (
    "identity", "sampled", "host_ram_free", "docker_ram", "docker_cpus", "host_free",
    "evidence_free", "fallback_free", "logical", "allocated", "db_bytes", "job_running",
    "app_bytes", "pg_bytes", "app_docker_cli_bytes", "pg_docker_cli_bytes", "app_rss",
    "app_oom", "pg_oom", "app_memory_peak", "pg_memory_peak", "app_cpu_usec", "pg_cpu_usec",
    "app_cpu_percent", "pg_cpu_percent", "pg_fs_free", "evidence_bytes", "runner_alive",
    "supervisor_alive", "cancel_requested", "root_started",
)


def finite(value):
    try:
        return type(value) in (int, float) and math.isfinite(value)
    except OverflowError:
        return False


def fresh(value, now):
    # Same ten-second freshness contract as the formal lease/observation.
    return finite(now) and finite(value) and 0 <= now - value <= 10


def mapping(value):
    return value if isinstance(value, dict) else {}


def identity_valid(expected):
    try:
        return (all(isinstance(expected.get(k), str) and re.fullmatch(pattern, expected[k])
                    for k, pattern in (("harness_sha", r"[0-9a-f]{40}"),
                                       ("app_id", r"[0-9a-f]{64}"),
                                       ("pg_id", r"[0-9a-f]{64}"),
                                       ("system_identifier", r"[0-9]+"),
                                       ("volume_id", r"[A-Za-z0-9_-]{1,128}"),
                                       ("database", r"f02_[0-9a-f]{32}_test")))
                and str(UUID(expected["run_id"])) == expected["run_id"]
                and str(UUID(expected["marker"])) == expected["marker"]
                and type(expected.get("oid")) is int and expected["oid"] > 0
                and expected.get("executor_sha256") == EXECUTOR_SHA256
                and expected["app_id"] != expected["pg_id"])
    except (KeyError, TypeError, ValueError):
        return False


def complete_collect(value):
    value = mapping(value)
    if not set(COLLECT_FIELDS) <= value.keys():
        return False
    booleans = {"app_oom", "pg_oom", "runner_alive", "supervisor_alive",
                "cancel_requested", "job_running"}
    special = booleans | {"identity", "root_started", "app_cpu_percent", "pg_cpu_percent"}
    return (all(type(value[k]) is bool for k in booleans)
            and all(finite(value[k]) and value[k] >= 0 for k in set(COLLECT_FIELDS) - special)
            and value["app_rss"] > 0
            and all(isinstance(value[k], str) and re.fullmatch(r"[0-9]+(?:\.[0-9]+)?%",
                                                            value[k])
                    for k in ("app_cpu_percent", "pg_cpu_percent"))
            and bool(mapping(value["identity"]).get("volume"))
            and all(type(mapping(value["identity"]).get(k)) is int
                    for k in ("device", "inode"))
            and (value["root_started"] is None or finite(value["root_started"]))
            and value["runner_alive"] and value["supervisor_alive"]
            and not value["app_oom"] and not value["pg_oom"]
            and not value["cancel_requested"])


def _review(facts, expected, *, now, image_allowlist=None):
    """Compare offline evidence to separately supplied review identities.

    The optional allowlist is for independently reviewed policy or offline test
    fixtures, never inferred from image inspection or from the observations.
    The CLI exposes no option to override the missing operational approval.
    This function has no executor callback and cannot authorize side effects.
    """
    facts, expected = mapping(facts), mapping(expected)
    reasons = []

    def need(condition, code):
        if not condition:
            reasons.append(code)

    need(identity_valid(expected), "EXPECTED_IDENTITY")
    need(fresh(facts.get("sampled_epoch"), now), "SNAPSHOT_FRESHNESS")
    git = mapping(facts.get("git"))
    need(all(git.get(k) == expected.get("harness_sha") for k in
             ("head", "origin_master", "github_master"))
         and git.get("pinned_sources_verified") is True
         and git.get("business_sources_verified") is True, "GIT_IDENTITY")
    need(git.get("dirty_paths") == [], "GIT_WORKTREE")
    allowlist = APPROVED_IMAGE_ALLOWLIST if image_allowlist is None else image_allowlist
    need(allowlist == TASK_IMAGE_CANDIDATES, "IMAGE_AUTHORITY_MISSING")
    images = mapping(facts.get("images"))
    for role, digest in TASK_IMAGE_CANDIDATES.items():
        image = mapping(images.get(role))
        need(image.get("digest") == digest, "IMAGE_IDENTITY")
        need(image.get("os") == "linux" and image.get("architecture") == "amd64"
             and all(image.get(k) is True for k in ("launch_config_verified", "user_verified",
                                                    "health_requirement_verified")),
             "IMAGE_CONFIGURATION")
    db = mapping(facts.get("database"))
    need(all(db.get(k) == expected.get(k) for k in
             ("pg_id", "marker", "system_identifier", "volume_id", "oid"))
         and db.get("name") == expected.get("database")
         and db.get("owner") == "factor02_owner" and type(db.get("version")) is int
         and db["version"] == 17, "DATABASE_IDENTITY")
    need(db.get("current") == MIGRATION_HEAD and db.get("heads") == [MIGRATION_HEAD]
         and git.get("migration_chain_verified") is True, "DATABASE_MIGRATION")
    need(db.get("purpose") == "SYNTHETIC_OWNED"
         and db.get("new_exclusive_volume") is True
         and isinstance(db.get("name"), str)
         and re.fullmatch(r"f02_[0-9a-f]{32}_test", db["name"]), "DATABASE_ISOLATION")
    fallback = mapping(facts.get("fallback"))
    need(all(isinstance(fallback.get(k), str) and fallback[k] for k in
             ("vhdx_disk", "evidence_disk", "fallback_disk"))
         and fallback.get("fallback_disk") not in
         (fallback.get("vhdx_disk"), fallback.get("evidence_disk"))
         and type(fallback.get("free_bytes")) is int and fallback["free_bytes"] >= 1024**3
         and fallback.get("readback_verified") is True, "FALLBACK_PHYSICAL")
    executor = mapping(facts.get("executor"))
    need(executor.get("entrypoint") == "scripts.business_recalc_measure:main"
         and executor.get("worker") == "app.services.job_worker:execute_claimed_job"
         and executor.get("sha256") == EXECUTOR_SHA256
         and executor.get("run_id") == expected.get("run_id"), "EXECUTOR_BINDING")
    lease = mapping(facts.get("lease"))
    need(lease.get("state") == "ADMITTED", "LEASE_STATE")
    need(all(lease.get(k) == expected.get(k) for k in
             ("run_id", "harness_sha", "app_id", "pg_id"))
         and lease.get("business_sha") == BUSINESS_SHA
         and lease.get("app_image") == TASK_IMAGE_CANDIDATES["APP"]
         and lease.get("pg_image") == TASK_IMAGE_CANDIDATES["PG"], "LEASE_BINDING")
    need(fresh(lease.get("observed_epoch"), now)
         and finite(now) and finite(lease.get("hard_deadline_epoch"))
         and 0 < lease["hard_deadline_epoch"] - now <= 4500, "LEASE_FRESHNESS")
    need(complete_collect(facts.get("collect")), "COLLECT_INCOMPLETE")
    resource = mapping(facts.get("resource_guard"))
    try:
        # Reuse the formal pure budget checker; do not copy/relax its thresholds.
        from scripts.factor02_measurement import ResourceGuard

        guard = ResourceGuard(resource["scale"], facts["collect"],
                              wave_started=resource["wave_started"],
                              arm_started=resource["arm_started"],
                              wave_growth_start=resource["wave_growth_start"])
        guard.check(facts["collect"], now=resource["observed_monotonic"], preflight=True)
    except Exception:
        need(False, "RESOURCE_GUARD_REJECTED")
    return dict(status="HOLD" if reasons else "STATIC_CONDITIONS_MATCH",
                reasons=sorted(set(reasons)), execution_authorized=False,
                runtime_verified=False, business_entry_calls=0, business_root_runs=0,
                new_resources=0, valid_samples=0)


def review(facts, expected, *, now, image_allowlist=None):
    """Fail closed even for malformed caller input; never echo exception text."""
    try:
        return _review(facts, expected, now=now, image_allowlist=image_allowlist)
    except Exception:
        return dict(status="HOLD", reasons=["INPUT_SHAPE"], execution_authorized=False,
                    runtime_verified=False, business_entry_calls=0, business_root_runs=0,
                    new_resources=0, valid_samples=0)


def read_regular(root, relative):
    root = Path(root).absolute()
    relative = Path(relative)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("CPD_PATH")
    path = root / relative
    if not path.is_relative_to(root):
        raise ValueError("CPD_PATH")
    for part in (path, *path.parents):
        info = part.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError("CPD_PATH")
    if not path.is_file() or path.stat().st_size > 8 * 1024**2:
        raise ValueError("CPD_PATH")
    return path.read_bytes()


def repository_facts(root):
    """Local read-only Git/source/AST checks, not a remote GitHub verification."""
    import time

    root = Path(root).absolute()
    deadline = time.monotonic()+30

    def git(*args):
        remaining = deadline-time.monotonic()
        if remaining <= 0:
            raise ValueError("CPD_GIT_TIMEOUT")
        try:
            result = subprocess.run(["git", "-c", "core.autocrlf=true", "-C", str(root), *args],
                                    capture_output=True, timeout=remaining, check=False)
        except subprocess.TimeoutExpired:
            raise ValueError("CPD_GIT_TIMEOUT") from None
        if time.monotonic() >= deadline:
            raise ValueError("CPD_GIT_TIMEOUT")
        if result.returncode or len(result.stdout) > 1024**2:
            raise ValueError("CPD_GIT")
        return result.stdout.decode("utf-8").strip()

    verified = all(hashlib.sha256(read_regular(root, name).replace(b"\r\n", b"\n"))
                   .hexdigest() == digest for name, digest in PINNED_SOURCES.items())
    revisions = {}
    for path in sorted((root / "migrations/versions").glob("*.py")):
        tree = ast.parse(read_regular(root, path.relative_to(root)).decode("utf-8"))
        values = {}
        for node in tree.body:
            targets = (node.targets if isinstance(node, ast.Assign)
                       else [node.target] if isinstance(node, ast.AnnAssign) else [])
            for target in targets:
                if isinstance(target, ast.Name) and target.id in ("revision", "down_revision"):
                    values[target.id] = ast.literal_eval(node.value)
        if values:
            revision = values["revision"]
            if revision in revisions:
                raise ValueError("CPD_MIGRATION")
            parent = values["down_revision"]
            revisions[revision] = ([parent] if isinstance(parent, str) else list(parent or []))
    parents = {p for values in revisions.values() for p in values}
    heads = sorted(set(revisions) - parents)
    seen, pending = set(), list(heads)
    while pending:
        current = pending.pop()
        if current in seen or current not in revisions:
            raise ValueError("CPD_MIGRATION")
        seen.add(current)
        pending.extend(revisions[current])
    business_diff = [
        p for p in git("diff", "--name-only", BUSINESS_SHA, "--",
                       "backend", "config", "migrations").splitlines() if p
    ]
    from scripts.factor02_runtime_contract import (
        FACTOR03_ALLOWED_BUSINESS_PATHS,
        FACTOR08_ALLOWED_BUSINESS_PATHS,
    )

    return dict(head=git("rev-parse", "HEAD"), origin_master=git("rev-parse", "origin/master"),
                dirty_paths=git("status", "--porcelain", "--untracked-files=all").splitlines(),
                pinned_sources_verified=verified,
                business_sources_verified=not business_diff,
                factor03_business_sources_verified=(
                    set(business_diff) <= FACTOR03_ALLOWED_BUSINESS_PATHS
                ),
                factor08_business_sources_verified=(
                    set(business_diff) <= FACTOR08_ALLOWED_BUSINESS_PATHS
                ),
                migration_chain_verified=heads == [MIGRATION_HEAD] and seen == set(revisions),
                migration_heads=heads)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--facts", type=Path, required=True)
    parser.add_argument("--expected", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        facts = json.loads(read_regular(args.facts.parent, args.facts.name))
        expected = json.loads(read_regular(args.expected.parent, args.expected.name))
        local = repository_facts(args.root)
        # GitHub SHA remains an external observation, never inferred from origin.
        local["github_master"] = mapping(mapping(facts).get("git")).get("github_master")
        facts["git"] = local
        result = review(facts, expected, now=time.time())
    except Exception:
        result = dict(status="HOLD", reasons=["INPUT_OR_REPOSITORY_UNVERIFIED"],
                      execution_authorized=False, runtime_verified=False,
                      business_entry_calls=0, business_root_runs=0,
                      new_resources=0, valid_samples=0)
    print(json.dumps(result, sort_keys=True))
    return 2 if result["status"] == "HOLD" else 0


if __name__ == "__main__":
    raise SystemExit(main())
