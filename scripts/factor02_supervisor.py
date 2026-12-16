"""Windows FACTOR-02 preflight and finite observation; never starts a workload.

Container creation is an explicit operator action after preflight. This module
accepts only exact owned IDs, never searches, restarts, deletes or prunes Docker
resources. A rejected/unknown observation cannot mint a child admission.
"""

import argparse
import ctypes
import hashlib
import json
import math
import os
import re
import shutil
import stat
import subprocess
import time
from contextvars import ContextVar
from decimal import Decimal
from pathlib import Path
from uuid import UUID

from scripts.factor02_measurement import (
    BASE,
    GIB,
    ResourceGuard,
    measure_host,
    parse_cgroup,
    require,
)
from scripts.factor02_measurement import write_new as measurement_write_new

DOCKER_DEADLINE = ContextVar("factor02_docker_deadline", default=None)
DOCKER_TARGETS = ContextVar("factor02_docker_targets", default=None)
DOCKER_FAILURES = ContextVar("factor02_docker_failures", default=None)
ADMISSION_STAGE = ContextVar("factor02_admission_stage", default="UNKNOWN")
# Set only by this invocation's Launcher Host; standalone contracts are unchanged.
OUTPUT_GUARD = ContextVar("factor02_output_guard", default=None)
RESULT_WRITER = ContextVar("factor02_result_writer", default=None)
OWNED_LEASE_PENDING = ContextVar("factor02_owned_lease_pending", default=None)
OUTPUT_ERROR_CODES = frozenset({"F02_OUTPUT_UNOWNED", "F02_OUTPUT_IDENTITY",
    "F02_OUTPUT_DEADLINE", "F02_OUTPUT_WRITE", "F02_OUTPUT_READBACK"})
# Only storage-boundary failures, never arbitrary business ValueError text.
OUTPUT_GUARD_ERRORS = {code: code for code in OUTPUT_ERROR_CODES} | {
    **dict.fromkeys(("absolute local host path required", "host links or reparse points forbidden",
        "regular nonempty file or directory required", "F02_MOUNT_SOURCE",
        "F02_PHYSICAL_DISK_PLATFORM", "F02_PHYSICAL_DISK_IDENTITY",
        "F02_FALLBACK_VOLUME_NOT_INDEPENDENT", "F02_AUTHORIZATION_PATH",
        "F02_AUTHORIZATION_LINK", "F02_AUTHORIZATION_REPLACED", "F02_OUTPUT_LINK"),
        "F02_OUTPUT_IDENTITY"),
    "F02_DEADLINE": "F02_OUTPUT_DEADLINE", "F02_OUTPUT_BUDGET": "F02_OUTPUT_WRITE",
    "F02_AUTHORIZATION_SIZE": "F02_OUTPUT_READBACK", "F02_IDENTITY_JSON": "F02_OUTPUT_READBACK",
}
FAILURE_STAGES = frozenset({"UNKNOWN", "WAVE_INVENTORY", "OBSERVER_SETUP", "CLAIM",
    "CONTAINER_IDENTITY", "PG_IDENTITY", "HOST_VHDX", "CONTAINER_RESOURCES",
    "EXECUTOR_EVIDENCE", "RESOURCE_GUARD", "INITIAL_EVIDENCE", "INITIAL_LEASE",
    "WAVE_VALIDATION", "HOST_PREPARE", "HOST_PREFLIGHT", "WAVE_RESERVE",
    "PG_VOLUME_CREATE", "PG_CONTAINER_CREATE", "PG_CONTAINER_START", "PG_FINAL_READINESS",
    "PG_IDENTITY_QUERY", "PG_CONFIGURATION", "PG_DATABASE_ALLOWLIST", "FIRST_ARM_PREFLIGHT",
    "APP_IDENTITY_SEAL", "APP_CONTAINER_CREATE", "APP_CONTAINER_START", "APP_MONITOR",
    "FINAL_EXIT", "FINAL_RECEIPT"})
STAGE_ERROR_CODES = {stage: "F02_"+stage+"_FAILED" for stage in FAILURE_STAGES
                     if stage != "UNKNOWN"}
# Only exact literal codes are publishable, never an exception message/prefix.
SAFE_ERROR_CODES = frozenset({
    "F02_CONTAINER_COUNT", "F02_MULTIPLE_PG", "F02_ATTEMPT_ID_REUSED", "F02_OUTPUT_PATH",
    "F02_RUN_ID", "F02_WAVE_ID", "F02_HARNESS_ID", "F02_CONTAINER_ID",
    "F02_CONTAINER_OWNERSHIP", "F02_CONTAINER_BOUNDARY", "F02_NETWORK", "F02_PG_MOUNT",
    "F02_PG_VOLUME_OWNERSHIP", "F02_EXTERNAL_PG_VOLUME", "F02_APP_BOUNDARY",
    "F02_ESCAPE_MOUNT", "F02_RUN_OWNERSHIP", "F02_APP_MOUNTS", "F02_APP_ENTRYPOINT",
    "F02_APP_COMMAND", "F02_PG_CONFIGURATION", "F02_UNEXPECTED_DATABASES",
    "F02_VHDX_IDENTITY", "F02_CONFIGURED_VHDX_MISMATCH", "F02_ALLOCATED_SIZE_UNAVAILABLE",
    "F02_ALLOCATED_SIZE_FAILED", "F02_VHDX_CAPACITY_INCONSISTENT", "F02_SAMPLE_STALE",
    "F02_LINUX_ENGINE_REQUIRED", "F02_FALLBACK_VOLUME_NOT_INDEPENDENT",
    "F02_WINDOWS_HOST_REQUIRED", "F02_HOST_RAM_UNAVAILABLE", "F02_RESOURCE_DEFERRED",
    "F02_CONTAINER_METRICS", "F02_CONTAINER_METRIC_IDENTITY", "F02_DOCKER_METRIC",
    "F02_CGROUP_UNAVAILABLE", "F02_CGROUP_CURRENT_UNAVAILABLE", "F02_APP_RSS",
    "F02_CONTAINER_FILESYSTEM", "F02_ROOT_IDENTITY", "F02_ROOT_CLOCK",
    "F02_ROOT_START_MISSING", "F02_DATABASE_CREATION_UNCONFIRMED", "F02_DATABASE_NAME",
    "F02_DATABASE_OWNERSHIP", "F02_DATABASE_IDENTITY", "F02_EVIDENCE_LINK",
    "F02_WAVE_VHDX_IDENTITY", "F02_RESOURCE_NOT_MEASURED", "F02_RESOURCE_INVALID",
    "F02_SUPERVISOR_LOST", "F02_RUNNER_LOST", "F02_DEADLINE", "F02_USER_CANCEL",
    "F02_OUTPUT_FAILED", "F02_OOM", "F02_HOST_DISK", "F02_HOST_RAM",
    "F02_DOCKER_RESOURCES", "F02_FILESYSTEM_SPACE", "F02_ARM_DISK_GROWTH",
    "F02_WAVE_DISK_GROWTH", "F02_DATABASE_GROWTH", "F02_EVIDENCE_BUDGET",
    "F02_APP_MEMORY", "F02_PG_MEMORY", "F02_ROOT_TIMEOUT", "F02_HEARTBEAT_STALE",
    "F02_DOCKER_UNAVAILABLE", "F02_WAVE_BLOCKED", "F02_WAVE_EXISTS",
    "F02_WAVE_CLOCK_CHANGED", "F02_ARM_ORDER", "F02_PREVIOUS_ARM_INCOMPLETE",
    "F02_INSUFFICIENT_REMAINING_BUDGET", "F02_IMAGE_POLICY_HOLD", "F02_IMAGE_IDENTITY",
    "F02_IMAGE_POLICY_IDENTITY", "F02_IDENTITY_MOUNT", "F02_IDENTITY_WRITABLE_ALIAS",
    "F02_IDENTITY_LINK", "F02_EXECUTION_IDENTITY_CHANGED", "F02_EXECUTION_CONFIG",
    "F02_HARD_DEADLINE", "F02_APP_USER", "F02_PG_ENTRYPOINT", "F02_PG_COMMAND",
    "F02_ENVIRONMENT", "F02_APP_TMPFS", "F02_LEASE_PATH", "F02_OUTPUT_EQUIVALENCE",
    "F02_PHYSICAL_DISK_CHANGED", "F02_PHYSICAL_DISK_IDENTITY"})

SAFE_ERROR_CODES |= frozenset({"F02_PG_READINESS_TIMEOUT", "F02_PG_READINESS_BUDGET",
    "F02_PG_READINESS_PROTOCOL", "F02_PG_STATE", "F02_IMAGE_IDENTITY",
    "F02_PG_COMMAND", "F02_ENVIRONMENT", "F02_LEASE_LINK", "F02_LEASE_PENDING_UNKNOWN",
    "F02_LEASE_REVOKED", "F02_LEASE_CONFIRM_FAILED", "F02_LEASE_REVOCATION_FAILED",
    "F02_DATABASE_CREATION_TIMEOUT", "F02_DATABASE_SESSION_DRAIN_TIMEOUT",
    "F02_DATABASE_SESSION_OBSERVATION_FAILED", "F02_DATABASE_SESSION_TYPE_UNKNOWN"})
DB_CREATION_MAX_SECONDS = 30
DB_SESSION_DRAIN_MAX_SECONDS = 10
DB_SESSION_DRAIN_POLL_SECONDS = 0.25
DB_SESSION_DRAIN_ZERO_CONFIRMATIONS = 2
KNOWN_OTHER_BACKEND_TYPES = frozenset({
    "autovacuum launcher", "background worker", "parallel worker",
    "logical replication worker", "logical replication launcher",
    "slotsync worker", "walsender", "standalone backend",
})
LEASE_IDENTITY_FIELDS = (
    "run_id", "wave_id", "business_sha", "harness_sha", "app_id", "pg_id",
    "app_image", "pg_image", "policy_sha256", "execution_config_sha256",
    "marker", "system_identifier", "hard_deadline_epoch",
    "execution_mode", "source_fingerprint", "optimization_mode",
)
# Fixed probe only: WAIT denotes documented entrypoint initialization or TCP not ready.
# No credentials, SQL or dynamic shell arguments. Unexpected process/errors fail closed.
PG_READINESS_PROBE = (
    'set -eu; name=$(cat /proc/1/comm); '
    'case "$name" in postgres) ;; '
    'bash|docker-entrypoi|gosu) printf WAIT; exit 0;; *) exit 1;; esac; '
    'expected=$(readlink -f "$(command -v postgres)"); actual=$(readlink /proc/1/exe); '
    '[ "$actual" = "$expected" ] || exit 1; '
    'if pg_isready -q -h 127.0.0.1 -p 5432 -t 1 -U factor02_owner '
    '-d factor02_control_test; then printf READY; '
    'else code=$?; case "$code" in 1|2) printf WAIT;; *) exit 1;; esac; fi'
)
DOCKER_OPERATIONS = frozenset({"stats", "exec_cgroup_cat", "top_rss", "exec_df",
    "exec_psql", "exec_pg_readiness", "inspect", "ps", "info", "other"})
STDERR_CLASSES = frozenset({"DAEMON_UNAVAILABLE", "CONTAINER_NOT_FOUND",
    "CONTAINER_NOT_RUNNING", "PERMISSION_DENIED", "RUNTIME_EXEC_ERROR",
    "RESOURCE_EXHAUSTED", "INVALID_REQUEST", "OTHER", "TIMEOUT", "CLIENT_UNAVAILABLE",
    "TOP_INVALID_FORMAT"})


def docker_diagnostic(args, *, code, started, timeout, stdout, stderr, classification=None):
    """Project captured bytes to fixed metadata; never retain argv or error text."""
    operation = args[0] if args and args[0] in {"stats", "inspect", "ps", "info"} else "other"
    targets = DOCKER_TARGETS.get() or {}
    roles = {role for role, identity in targets.items() if identity and identity in args}
    role = next(iter(roles)) if len(roles) == 1 else "BOTH"
    if args[:2] == ("volume", "inspect"):
        operation, role = "inspect", "PG"
    elif args[:1] == ("top",) and args[2:] in (("-eo", "rss"), ("-o", "pid,rss")):
        operation = "top_rss"
    elif args[:1] == ("exec",):
        offset = 4 if args[1:2] == ("--user",) else 2
        command = args[offset:]
        if command[:1] == ("cat",) and len(command) > 1 and all(
                path.startswith("/sys/fs/cgroup/") for path in command[1:]):
            operation = "exec_cgroup_cat"
        elif command[:1] == ("df",):
            operation = "exec_df"
        elif command[:1] == ("psql",):
            operation = "exec_psql"
        elif command == ("sh", "-c", PG_READINESS_PROBE):
            operation = "exec_pg_readiness"
    if classification is None:
        text = stderr[:16384].lower() if type(stderr) is bytes else b""
        patterns = (
            ("DAEMON_UNAVAILABLE", (b"cannot connect to the docker daemon",
                                    b"is the docker daemon running")),
            ("CONTAINER_NOT_FOUND", (b"no such container", b"no such object")),
            ("CONTAINER_NOT_RUNNING", (b"is not running", b"container is paused")),
            ("PERMISSION_DENIED", (b"permission denied", b"access is denied",
                                   b"operation not permitted")),
            ("RUNTIME_EXEC_ERROR", (b"oci runtime exec failed", b"executable file not found")),
            ("RESOURCE_EXHAUSTED", (b"no space left on device", b"cannot allocate memory",
                                    b"out of memory", b"resource temporarily unavailable")),
            ("INVALID_REQUEST", (b"invalid argument", b"unknown flag",
                                 b"invalid reference format")),
        )
        classification = next((name for name, needles in patterns
                               if any(needle in text for needle in needles)), "OTHER")
        # Confirmed daemon rejection, specific to top's required PID column.
        # Never classify a generic format/ps error or another operation this way.
        if operation == "top_rss" and text.splitlines()[:1] == [
                b"error response from daemon: couldn't find pid field in ps output"]:
            classification = "TOP_INVALID_FORMAT"
    elapsed = time.monotonic()-started
    stage = ADMISSION_STAGE.get()
    return dict(failure_stage=stage if stage in FAILURE_STAGES else "UNKNOWN",
        docker_operation=operation, target_role=role, return_code=code,
        elapsed_ms=round(elapsed*1000, 3) if 0 <= elapsed < float("inf") else None,
        timeout_ms=round(timeout*1000, 3),
        stdout_bytes=len(stdout) if type(stdout) is bytes else None,
        stderr_bytes=len(stderr) if type(stderr) is bytes else None,
        stderr_sha256=hashlib.sha256(stderr).hexdigest() if type(stderr) is bytes else None,
        stderr_class=classification)


def safe_docker_diagnostic(value):
    """Reject arbitrary exception attachments instead of serializing their contents."""
    if type(value) is not dict or set(value) != {"failure_stage", "docker_operation",
            "target_role", "return_code", "elapsed_ms", "timeout_ms", "stdout_bytes",
            "stderr_bytes", "stderr_sha256", "stderr_class"}:
        return None
    if (value["failure_stage"] not in FAILURE_STAGES
            or value["docker_operation"] not in DOCKER_OPERATIONS
            or value["target_role"] not in {"APP", "PG", "BOTH"}
            or value["stderr_class"] not in STDERR_CLASSES):
        return None
    for key in ("return_code", "stdout_bytes", "stderr_bytes", "elapsed_ms", "timeout_ms"):
        item = value[key]
        types = {int, float} if key.endswith("_ms") else {int}
        if item is not None and (type(item) not in types
                or not -float("inf") < item < float("inf")
                or (key != "return_code" and item < 0)):
            return None
    digest = value["stderr_sha256"]
    if digest is not None and (type(digest) is not str
                              or re.fullmatch(r"[0-9a-f]{64}", digest) is None):
        return None
    return dict(value)


def record_docker_failure(exc, args, **facts):
    # Diagnostics must not replace the primary failure or open admission.
    try:
        value = safe_docker_diagnostic(docker_diagnostic(args, **facts))
    except Exception:
        value = None
    if value is None:
        value = dict(failure_stage="UNKNOWN", docker_operation="other", target_role="BOTH",
            return_code=None, elapsed_ms=None, timeout_ms=None, stdout_bytes=None,
            stderr_bytes=None, stderr_sha256=None, stderr_class="OTHER")
    exc.factor02_docker_diagnostic = value
    records = DOCKER_FAILURES.get()
    if records is not None:
        records.append(value)
    return exc


def safe_failure(exc, stage="UNKNOWN"):
    name = type(exc).__name__ if type(exc) in {
        ValueError, OSError, FileNotFoundError, FileExistsError, PermissionError,
        TimeoutError, ConnectionError, RuntimeError, KeyError, TypeError,
        json.JSONDecodeError, subprocess.TimeoutExpired} else "Exception"
    code = exc.args[0] if type(exc) is ValueError and len(exc.args) == 1 else None
    result = dict(error_class=name, error_code=code if type(code) is str
                and code in SAFE_ERROR_CODES else STAGE_ERROR_CODES.get(
                    stage, "F02_UNKNOWN_EXCEPTION"))
    try:
        diagnostic = safe_docker_diagnostic(getattr(exc, "factor02_docker_diagnostic", None))
    except Exception:
        diagnostic = None
    if diagnostic is not None:
        result["docker_failure"] = diagnostic
    return result


def docker(*args, timeout=5):
    started = time.monotonic()
    deadline = DOCKER_DEADLINE.get()
    if deadline is not None:
        remaining = deadline-time.monotonic()
        require(remaining > 0, "F02_DEADLINE")
        timeout = min(timeout, remaining)
    try:
        result = subprocess.run(["docker", *args], capture_output=True,
                                timeout=timeout, check=False)
    except subprocess.TimeoutExpired as original:
        # Do not propagate subprocess.cmd/output/stderr or arbitrary OS messages.
        raise record_docker_failure(subprocess.TimeoutExpired("docker", timeout), args,
            code=None, started=started, timeout=timeout, stdout=original.stdout,
            stderr=original.stderr, classification="TIMEOUT") from None
    except OSError as original:
        kind = type(original) if type(original) in {FileNotFoundError, PermissionError} else OSError
        classification = {FileNotFoundError: "CLIENT_UNAVAILABLE",
                          PermissionError: "PERMISSION_DENIED"}.get(kind, "OTHER")
        raise record_docker_failure(kind("F02_DOCKER_UNAVAILABLE"), args,
            code=None, started=started, timeout=timeout, stdout=None, stderr=None,
            classification=classification) from None
    if result.returncode != 0:
        raise record_docker_failure(ValueError("F02_DOCKER_UNAVAILABLE"), args,
            code=result.returncode, started=started, timeout=timeout,
            stdout=result.stdout, stderr=result.stderr) from None
    return result.stdout.decode("utf-8")


def host_ram():
    require(os.name == "nt", "F02_WINDOWS_HOST_REQUIRED")

    class Memory(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong),
                    *[(key, ctypes.c_ulonglong) for key in (
                        "total_phys", "avail_phys", "total_page", "avail_page",
                        "total_virtual", "avail_virtual", "avail_extended")]]

    value = Memory()
    value.length = ctypes.sizeof(value)
    require(ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(value)) != 0,
            "F02_HOST_RAM_UNAVAILABLE")
    return value.avail_phys


def host_preflight(vhdx, evidence, fallback, *, launch=True):
    from scripts.diagnostics.factor_recovery_r6_host_disk_guard import (
        checked_host_path,
        discover_vhdx,
        fixed_volume,
        volume_identity,
        volume_root,
        volume_type,
    )

    # Do not print daemon metadata, host paths, env or Docker inspection payloads.
    info = json.loads(docker("info", "--format", "{{json .}}"))
    require(info.get("OSType") == "linux", "F02_LINUX_ENGINE_REQUIRED")
    facts = measure_host(vhdx)
    volumes = [fixed_volume(checked_host_path(p, directory=True), volume_root,
                            volume_type, volume_identity) for p in (evidence, fallback)]
    require(volumes[1]["identity"] not in {
        facts["identity"]["volume"], volumes[0]["identity"]}, "F02_FALLBACK_VOLUME_NOT_INDEPENDENT")
    facts["identity"].update(evidence_volume=volumes[0]["identity"],
                             fallback_volume=volumes[1]["identity"])
    require(Path(vhdx).samefile(discover_vhdx()), "F02_CONFIGURED_VHDX_MISMATCH")
    facts.update(host_ram_free=host_ram(), docker_ram=info["MemTotal"],
                 docker_cpus=info["NCPU"], evidence_free=shutil.disk_usage(evidence).free,
                 fallback_free=shutil.disk_usage(fallback).free)
    if launch:
        require(facts["host_ram_free"] >= 10*GIB and facts["docker_ram"] >= 9*GIB
                and facts["docker_cpus"] >= 4, "F02_RESOURCE_DEFERRED")
        require(facts["host_free"] >= 20*GIB and facts["evidence_free"] >= 8*GIB
                and facts["fallback_free"] >= GIB, "F02_RESOURCE_DEFERRED")
    return facts


def container(identity, *, wave_id, role, image):
    require(re.fullmatch(r"[0-9a-f]{64}", identity) is not None, "F02_CONTAINER_ID")
    value, = json.loads(docker("inspect", identity))
    host, config = value["HostConfig"], value["Config"]
    require(re.fullmatch(r"sha256:[0-9a-f]{64}", image) is not None
            and value["Id"] == identity and value["Image"] == image
            and config.get("Labels", {}).get("space.factor02.wave") == wave_id,
            "F02_CONTAINER_OWNERSHIP")
    require(host["NanoCpus"] == 2_000_000_000
            and host["Memory"] == (4 if role == "app" else 3)*GIB
            and host["MemorySwap"] == host["Memory"]
            and host["RestartPolicy"]["Name"] == "no"
            and not host.get("Privileged") and host.get("PidMode", "") == ""
            and host.get("CgroupnsMode") == "private"
            and not host.get("CapAdd") and not host.get("Devices")
            and not host.get("PortBindings")
            and not any(value["NetworkSettings"].get("Ports", {}).values()),
            "F02_CONTAINER_BOUNDARY")
    if role == "pg":
        require(host["NetworkMode"] == "none", "F02_NETWORK")
        for mount in value.get("Mounts", []):
            if mount.get("Type") == "bind" and mount.get("Destination") == "/run/secrets":
                require(mount.get("RW") is False, "F02_PG_MOUNT")
                continue  # Exact source and full mount set checked by verify_runtime.
            require(mount.get("Type") == "volume"
                    and mount.get("Destination") == "/var/lib/postgresql/data",
                    "F02_PG_MOUNT")
            volume, = json.loads(docker("volume", "inspect", mount["Name"]))
            require((volume.get("Labels") or {}).get("space.factor02.wave") == wave_id,
                    "F02_PG_VOLUME_OWNERSHIP")
            require(volume.get("Driver") == "local" and not volume.get("Options"),
                    "F02_EXTERNAL_PG_VOLUME")
    else:
        require(config.get("User") not in (None, "", "0", "root")
                and host.get("ReadonlyRootfs") is True
                and "ALL" in (host.get("CapDrop") or [])
                and any("no-new-privileges" in v for v in host.get("SecurityOpt", []))
                and host["NetworkMode"].startswith("container:"), "F02_APP_BOUNDARY")
    for mount in value.get("Mounts", []):
        require(mount.get("Destination") not in ("/var/run/docker.sock", "/proc", "/sys", "/")
                and not str(mount.get("Source", "")).lower().endswith(".env"),
                "F02_ESCAPE_MOUNT")
    return value


def quantity(value):
    match = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)(B|KiB|MiB|GiB|TiB)", value.strip())
    require(match is not None, "F02_DOCKER_METRIC")
    return int(Decimal(match[1]) * 1024**("B", "KiB", "MiB", "GiB", "TiB").index(match[2]))


def parse_app_rss(output):
    """Strict ps PID/RSS table: current per-process RSS in KiB, summed as bytes.

    Docker requires PID to filter the daemon's process list to this container.
    No thread options, unit fallback, stale value or alternate memory source.
    """
    require(type(output) is str and len(output) <= 1024**2, "F02_APP_RSS")
    rows = [line.split() for line in output.strip().splitlines()]
    require(len(rows) > 1 and rows[0] == ["PID", "RSS"], "F02_APP_RSS")
    pids, total = set(), 0
    for row in rows[1:]:
        require(len(row) == 2 and re.fullmatch(r"[1-9][0-9]*", row[0]) is not None
                and re.fullmatch(r"[0-9]+", row[1]) is not None, "F02_APP_RSS")
        try:
            pid, rss = int(row[0]), int(row[1])
        except ValueError:
            raise ValueError("F02_APP_RSS") from None
        require(pid not in pids, "F02_APP_RSS")
        pids.add(pid)
        total += rss*1024
    require(total > 0, "F02_APP_RSS")
    return total


def sample_app_rss(identity):
    # One verified command, using docker()'s unchanged 5s/shared-deadline guard.
    return parse_app_rss(docker("top", identity, "-o", "pid,rss"))


class LiveObservation:
    """Exact-ID read-only sampling and one owned Job cancellation/finite App stop."""
    def __init__(self, config, evidence, fallback):
        self.config, self.evidence, self.fallback = config, Path(evidence), Path(fallback)
        self.output = self.evidence / config["output_name"]
        require(self.output.parent == self.evidence and self.output.suffix == ".json",
                "F02_OUTPUT_PATH")
        require(str(UUID(config["run_id"])) == config["run_id"], "F02_RUN_ID")
        require(str(UUID(config["wave_id"])) == config["wave_id"], "F02_WAVE_ID")
        require(re.fullmatch(r"[0-9a-f]{40}", config["harness_sha"]), "F02_HARNESS_ID")
        self.root_id = None
        self.db_creation_state = "NO_INTENT"
        self.db_intent_first_seen = None
        self.db_intent_name = None
        self.db_confirmed = None
        self.last_session_drain = None
        self.db_facts = {
            "db_bytes": 0,
            "job_running": False,
            "db_creation_state": "NO_INTENT",
        }
        self.last_db = -float("inf")
        self.observer_sql_calls = 0
        self.root_started = None
        self.pg_identity_checked = False

    def inspected(self):
        from scripts.factor02_runtime_contract import (
            command,
            read_identity,
            require_policy,
            verify_runtime,
        )

        require_policy()
        config = self.config
        pg = container(config["pg_id"], wave_id=config["wave_id"], role="pg",
                       image=config["pg_image"])
        app = container(config["app_id"], wave_id=config["wave_id"], role="app",
                        image=config["app_image"])
        require(app["HostConfig"]["NetworkMode"] == "container:"+config["pg_id"],
                "F02_NETWORK")
        require(app["Config"].get("Labels", {}).get("space.factor02.run") == config["run_id"],
                "F02_RUN_OWNERSHIP")
        require(all(v["Destination"] in {"/workspace", "/evidence", "/run/secrets", "/tmp",
                                           "/run/factor02-identity"}
                    and (not v["RW"] or v["Destination"] in {"/evidence", "/tmp"})
                    for v in app.get("Mounts", [])), "F02_APP_MOUNTS")
        require(app["Config"].get("Entrypoint") in (None, [])
                and app["Config"].get("WorkingDir") == "/workspace",
                "F02_APP_ENTRYPOINT")
        require(app["Config"].get("Cmd") == command(config), "F02_APP_COMMAND")
        expected = read_identity(Path(config["identity_host_dir"])/"identity.json")
        verify_runtime(config, app, pg, expected)
        require(not hasattr(self, "execution_expected") or self.execution_expected == expected,
                "F02_EXECUTION_IDENTITY_CHANGED")
        self.execution_expected = expected
        return app, pg

    def query(self, sql, database):
        require(re.fullmatch(r"(?:f02_[0-9a-f]{32}_test|factor02_control_test)", database)
                is not None, "F02_DATABASE_NAME")
        self.observer_sql_calls += 1
        # The dedicated PG image must use this synthetic owner/control database.
        return docker("exec", "--user", "postgres", self.config["pg_id"], "psql", "-XAt",
                      "-v", "ON_ERROR_STOP=1", "-U", "factor02_owner", "-d", database,
                      "-c", sql).strip()

    def collect(self):
        # One observation's multiple Docker calls share the same freshness budget.
        token = DOCKER_DEADLINE.set(min(time.monotonic()+10,
                                       DOCKER_DEADLINE.get() or float("inf")))
        try:
            return self._collect()
        finally:
            DOCKER_DEADLINE.reset(token)

    def _validate_db_record(self, record):
        require(isinstance(record, dict), "F02_DATABASE_CREATION_UNCONFIRMED")
        require(record.get("run_id") == self.config["run_id"], "F02_DATABASE_OWNERSHIP")
        name = record.get("database")
        require(isinstance(name, str) and re.fullmatch(r"f02_[0-9a-f]{32}_test", name)
                is not None, "F02_DATABASE_NAME")
        for key in ("app_id", "pg_id", "marker", "system_identifier", "harness_sha"):
            if key in record and key in self.config:
                require(record[key] == self.config[key], "F02_DATABASE_OWNERSHIP")
        if "execution_identity" in record:
            exec_id = record["execution_identity"]
            require(isinstance(exec_id, dict), "F02_DATABASE_OWNERSHIP")
            for key in ("run_id", "wave_id", "app_id", "pg_id", "marker",
                        "system_identifier", "harness_sha"):
                if key in self.config:
                    require(exec_id.get(key) == self.config[key], "F02_DATABASE_OWNERSHIP")
        return name

    def _observe_database(self, app, began):
        intent_path = self.output.with_suffix(".db-intent.json")
        created_path = self.output.with_suffix(".db-created.json")
        require(not intent_path.is_symlink() and not created_path.is_symlink(),
                "F02_EVIDENCE_LINK")
        has_intent = intent_path.exists()
        has_created = created_path.exists()
        if not has_intent and not has_created:
            require(self.db_intent_name is None and self.db_confirmed is None,
                    "F02_DATABASE_CREATION_UNCONFIRMED")
            self.db_creation_state = "NO_INTENT"
            self.db_facts = {
                "db_bytes": 0,
                "job_running": False,
                "db_creation_state": "NO_INTENT",
            }
            return
        if has_created and not has_intent:
            self.db_creation_state = "CREATION_IDENTITY_INVALID"
            raise ValueError("F02_DATABASE_CREATION_UNCONFIRMED")
        try:
            intent = json.loads(intent_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError):
            self.db_creation_state = "CREATION_IDENTITY_INVALID"
            raise ValueError("F02_DATABASE_CREATION_UNCONFIRMED") from None
        try:
            name = self._validate_db_record(intent)
        except ValueError:
            self.db_creation_state = "CREATION_IDENTITY_INVALID"
            raise
        if self.db_intent_name is None:
            self.db_intent_name = name
        elif self.db_intent_name != name:
            self.db_creation_state = "CREATION_IDENTITY_INVALID"
            raise ValueError("F02_DATABASE_IDENTITY")
        if not has_created:
            if self.db_confirmed is not None:
                self.db_creation_state = "CREATION_FAILED"
                raise ValueError("F02_DATABASE_CREATION_UNCONFIRMED")
            require(not (self.evidence / "cancel.request").exists(), "F02_USER_CANCEL")
            app_state = app.get("State", {})
            pid = app_state.get("Pid")
            app_alive = (app_state.get("Running") is True
                         and not app_state.get("OOMKilled")
                         and (pid is None or (type(pid) is int and pid > 0)))
            if not app_alive or self.output.with_suffix(".failure.json").exists():
                self.db_creation_state = "CREATION_FAILED"
                raise ValueError("F02_DATABASE_CREATION_UNCONFIRMED")
            if self.db_intent_first_seen is None:
                self.db_intent_first_seen = began
            require(began >= self.db_intent_first_seen, "F02_SAMPLE_STALE")
            db_deadline = self.db_intent_first_seen + DB_CREATION_MAX_SECONDS
            arm_deadline = self.config.get("arm_deadline_monotonic")
            if type(arm_deadline) in (int, float) and math.isfinite(arm_deadline):
                db_deadline = min(db_deadline, arm_deadline - 330)
            if began > db_deadline:
                self.db_creation_state = "CREATION_TIMEOUT"
                raise ValueError("F02_DATABASE_CREATION_TIMEOUT")
            self.db_creation_state = "CREATION_PENDING"
            self.db_facts = {
                "db_bytes": "NOT_YET_AVAILABLE",
                "job_running": False,
                "db_creation_state": "CREATION_PENDING",
            }
            return
        if self.db_confirmed is None and self.db_intent_first_seen is not None:
            require(began >= self.db_intent_first_seen, "F02_SAMPLE_STALE")
            db_deadline = self.db_intent_first_seen + DB_CREATION_MAX_SECONDS
            arm_deadline = self.config.get("arm_deadline_monotonic")
            if type(arm_deadline) in (int, float) and math.isfinite(arm_deadline):
                db_deadline = min(db_deadline, arm_deadline - 330)
            if began > db_deadline:
                self.db_creation_state = "CREATION_TIMEOUT"
                raise ValueError("F02_DATABASE_CREATION_TIMEOUT")
        try:
            created = json.loads(created_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, ValueError):
            self.db_creation_state = "CREATION_IDENTITY_INVALID"
            raise ValueError("F02_DATABASE_CREATION_UNCONFIRMED") from None
        try:
            created_name = self._validate_db_record(created)
            require(created_name == name, "F02_DATABASE_IDENTITY")
            oid = created.get("oid")
            require(type(oid) is int and oid > 0, "F02_DATABASE_IDENTITY")
            require(created.get("owner") == "factor02_owner", "F02_DATABASE_OWNERSHIP")
            if self.db_confirmed is not None:
                require(self.db_confirmed == (created_name, oid), "F02_DATABASE_IDENTITY")
        except ValueError:
            self.db_creation_state = "CREATION_IDENTITY_INVALID"
            raise
        if self.db_confirmed is None or time.monotonic() - self.last_db >= 30:
            raw_db = self.query(
                "SELECT json_build_object('bytes',pg_database_size(current_database()),"
                "'oid',(SELECT d.oid::bigint FROM pg_database d "
                "WHERE d.datname=current_database()),"
                "'owner',(SELECT r.rolname FROM pg_database d JOIN pg_roles r "
                "ON r.oid=d.datdba WHERE d.datname=current_database()))",
                created_name,
            )
            try:
                db = json.loads(raw_db)
            except (TypeError, ValueError):
                raise ValueError("F02_DATABASE_IDENTITY") from None
            require(isinstance(db, dict)
                    and type(db.get("bytes")) is int and db["bytes"] > 0
                    and type(db.get("oid")) is int and db["oid"] == oid,
                    "F02_DATABASE_IDENTITY")
            require(db.get("owner") == "factor02_owner", "F02_DATABASE_OWNERSHIP")
            self.db_confirmed = (created_name, oid)
            self.db_creation_state = "CREATION_CONFIRMED"
            self.db_facts = {
                "db_bytes": db["bytes"],
                "job_running": False,
                "db_creation_state": "CREATION_CONFIRMED",
            }
            if self.root_id:
                job = json.loads(self.query("SELECT json_build_object('status',status,"
                    "'heartbeat',extract(epoch from heartbeat_at)) FROM public.job_run "
                    f"WHERE id='{self.root_id}'::uuid", created_name))
                self.db_facts.update(job_running=job["status"] == "RUNNING",
                                     heartbeat_epoch=job["heartbeat"])
            self.last_db = time.monotonic()

    def _collect(self):
        began = time.monotonic()
        ADMISSION_STAGE.set("CONTAINER_IDENTITY")
        app, pg = self.inspected()
        if not self.pg_identity_checked:
            ADMISSION_STAGE.set("PG_IDENTITY")
            actual = json.loads(self.query("SELECT json_build_object('version',"
                "current_setting('server_version_num')::int/10000,'marker',"
                "current_setting('v14.test_instance',true),'system_identifier',"
                "(SELECT system_identifier::text FROM pg_control_system()),"
                "'shared_buffers',pg_size_bytes(current_setting('shared_buffers')),"
                "'work_mem',pg_size_bytes(current_setting('work_mem')),"
                "'max_connections',current_setting('max_connections')::int,"
                "'autovacuum',current_setting('autovacuum'))", "factor02_control_test"))
            require(actual == dict(version=17, marker=self.config["marker"],
                    system_identifier=self.config["system_identifier"],
                    shared_buffers=GIB//2, work_mem=4*1024**2,
                    max_connections=20, autovacuum="on"), "F02_PG_CONFIGURATION")
            databases = set(self.query("SELECT datname FROM pg_database",
                                      "factor02_control_test").splitlines())
            require(databases == {"template0", "template1", "postgres", "factor02_control_test"},
                    "F02_UNEXPECTED_DATABASES")
            self.pg_identity_checked = True
        ADMISSION_STAGE.set("HOST_VHDX")
        host = host_preflight(self.config["vhdx"], self.evidence, self.fallback, launch=False)
        if "physical_disks" in self.config:
            from scripts.factor02_wave_launcher import physical_disks

            require(physical_disks(self.config["vhdx"], self.evidence, self.fallback)
                    == self.config["physical_disks"], "F02_PHYSICAL_DISK_CHANGED")
        # Running floors are checked by ResourceGuard, not the launch floors.
        ADMISSION_STAGE.set("CONTAINER_RESOURCES")
        stats = [json.loads(line) for line in docker("stats", "--no-stream", "--no-trunc",
            "--format", "{{json .}}", self.config["app_id"], self.config["pg_id"]).splitlines()]
        require(len(stats) == 2, "F02_CONTAINER_METRICS")
        by_id = {value["ID"]: value for value in stats}
        require(set(by_id) == {self.config["app_id"], self.config["pg_id"]},
                "F02_CONTAINER_METRIC_IDENTITY")
        stats = [by_id[self.config[key]] for key in ("app_id", "pg_id")]
        used = [quantity(v["MemUsage"].split("/")[0]) for v in stats]
        cgroups = []
        for identity in (self.config["app_id"], self.config["pg_id"]):
            rows = docker("exec", identity, "cat", "/sys/fs/cgroup/memory.current",
                          "/sys/fs/cgroup/memory.peak",
                          "/sys/fs/cgroup/cpu.stat", "/sys/fs/cgroup/memory.events").splitlines()
            cgroups.append(parse_cgroup(rows, with_current=True))
        app_rss = sample_app_rss(self.config["app_id"])
        free = []
        for identity, path in ((self.config["pg_id"], "/var/lib/postgresql/data"),
                               (self.config["app_id"], "/evidence")):
            row = docker("exec", identity, "df", "-B1", "--output=avail", path).splitlines()
            require(len(row) == 2 and row[1].strip().isdigit(), "F02_CONTAINER_FILESYSTEM")
            free.append(int(row[1]))
        ADMISSION_STAGE.set("EXECUTOR_EVIDENCE")
        root = self.output.with_suffix(".root.json")
        root_start = self.output.with_suffix(".root-start.json")
        if root_start.exists() and self.root_started is None:
            record = json.loads(root_start.read_text())
            require(record["run_id"] == self.config["run_id"], "F02_ROOT_IDENTITY")
            elapsed = time.time()-record["started_epoch"]
            require(0 <= elapsed <= 8*3600, "F02_ROOT_CLOCK")
            self.root_started = began-elapsed
        if root.exists() and self.root_id is None:
            record = json.loads(root.read_text())
            require(record["run_id"] == self.config["run_id"], "F02_ROOT_IDENTITY")
            self.root_id = str(UUID(record["job_id"]))
            require(self.root_started is not None, "F02_ROOT_START_MISSING")
        self._observe_database(app, began)
        files = list(self.evidence.rglob("*"))
        require(all(not p.is_symlink() for p in files), "F02_EVIDENCE_LINK")
        return dict(host, **self.db_facts, sampled=began,
                    app_bytes=cgroups[0]["current"], pg_bytes=cgroups[1]["current"],
                    app_docker_cli_bytes=used[0], pg_docker_cli_bytes=used[1],
                    app_rss=app_rss,
                    app_oom=app["State"]["OOMKilled"] or cgroups[0]["oom"],
                    pg_oom=pg["State"]["OOMKilled"] or cgroups[1]["oom"],
                    app_memory_peak=cgroups[0]["peak"], pg_memory_peak=cgroups[1]["peak"],
                    app_cpu_usec=cgroups[0]["cpu_usec"], pg_cpu_usec=cgroups[1]["cpu_usec"],
                    app_cpu_percent=stats[0]["CPUPerc"], pg_cpu_percent=stats[1]["CPUPerc"],
                    pg_fs_free=free[0], evidence_free=min(host["evidence_free"], free[1]),
                    evidence_bytes=sum(p.stat().st_size for p in files if p.is_file()),
                    runner_alive=app["State"]["Running"], supervisor_alive=True,
                    cancel_requested=(self.evidence / "cancel.request").exists(),
                    root_started=self.root_started)

    def cancel(self, reason):
        if self.root_id is None:
            return
        intent = json.loads(self.output.with_suffix(".db-created.json").read_text())
        require(intent["run_id"] == self.config["run_id"], "F02_DATABASE_OWNERSHIP")
        # Same data-lane advisory -> NO KEY UPDATE order as the existing cancel API.
        # Only this UUID root, original worker, confirmed RUNNING may be requested.
        self.query("BEGIN; SET LOCAL lock_timeout='1s'; SET LOCAL statement_timeout='3s'; "
            "SELECT pg_advisory_xact_lock(730720260915); "
            f"SELECT id FROM public.job_run WHERE id='{self.root_id}'::uuid "
            "FOR NO KEY UPDATE; UPDATE public.job_run SET cancel_requested=true,"
            "cancel_requested_at=COALESCE(cancel_requested_at,now()) "
            f"WHERE id='{self.root_id}'::uuid AND status='RUNNING' "
            "AND worker_id='biz-perf-isolated' AND execution_token IS NOT NULL "
            "AND NOT COALESCE((job_metadata->>'execution_unconfirmed')::boolean,false); COMMIT;",
            intent["database"])

    def stop(self, reason):
        self.inspected()  # Recheck exact IDs/ownership before affecting the App only.
        docker("stop", "--timeout", "10", self.config["app_id"], timeout=15)
        return self.finished()

    def finished(self):
        app, _ = self.inspected()
        return (not app["State"]["Running"] and app["State"]["Pid"] == 0
                and bool(app["State"].get("FinishedAt")))

    def _drain_database_sessions(self, database, deadline, *,
                                 clock=None, sleep=None):
        """Bounded drain to consecutive zero sessions without ignoring any backend type."""
        clock = time.monotonic if clock is None else clock
        sleep = time.sleep if sleep is None else sleep
        started = clock()
        drain_deadline = min(started + DB_SESSION_DRAIN_MAX_SECONDS, deadline - 40)
        outer_deadline = DOCKER_DEADLINE.get()
        if outer_deadline is not None:
            drain_deadline = min(drain_deadline, outer_deadline)
        polls = 0
        zero_confirmations = 0
        client_count = autovacuum_count = other_count = total = 0
        max_client = max_autovacuum = max_other = max_total = 0
        query_sql = (
            "SELECT COALESCE(json_agg(json_build_object("
            "'backend_type', backend_type, 'count', cnt) ORDER BY backend_type), '[]'::json) "
            "FROM (SELECT backend_type, count(*)::bigint AS cnt FROM pg_stat_activity "
            "WHERE datname=current_database() AND pid<>pg_backend_pid() "
            "GROUP BY backend_type) s"
        )

        def snapshot(status):
            return dict(
                status=status,
                polls=polls,
                elapsed_seconds=round(max(0.0, clock() - started), 3),
                total_sessions=total,
                client_backend_count=client_count,
                autovacuum_worker_count=autovacuum_count,
                other_backend_count=other_count,
                max_total_sessions=max_total,
                max_client_backend_count=max_client,
                max_autovacuum_worker_count=max_autovacuum,
                max_other_backend_count=max_other,
                zero_confirmations=zero_confirmations,
            )

        token = DOCKER_DEADLINE.set(drain_deadline)
        try:
            while True:
                if clock() >= drain_deadline:
                    self.last_session_drain = snapshot("TIMEOUT")
                    raise ValueError("F02_DATABASE_SESSION_DRAIN_TIMEOUT")
                polls += 1
                try:
                    raw = self.query(query_sql, database)
                except Exception as exc:
                    is_timeout = (
                        isinstance(exc, subprocess.TimeoutExpired)
                        or (isinstance(exc, ValueError) and exc.args == ("F02_DEADLINE",))
                    )
                    if is_timeout:
                        self.last_session_drain = snapshot("TIMEOUT")
                        err = ValueError("F02_DATABASE_SESSION_DRAIN_TIMEOUT")
                    else:
                        self.last_session_drain = snapshot("OBSERVATION_FAILED")
                        err = ValueError("F02_DATABASE_SESSION_OBSERVATION_FAILED")
                    diagnostic = getattr(exc, "factor02_docker_diagnostic", None)
                    if diagnostic is not None:
                        err.factor02_docker_diagnostic = diagnostic
                    raise err from None
                try:
                    rows = json.loads(raw)
                    require(isinstance(rows, list), "F02_DATABASE_SESSION_OBSERVATION_FAILED")
                except Exception:
                    self.last_session_drain = snapshot("OBSERVATION_FAILED")
                    raise ValueError("F02_DATABASE_SESSION_OBSERVATION_FAILED") from None
                client_count = autovacuum_count = other_count = 0
                for row in rows:
                    if not isinstance(row, dict):
                        self.last_session_drain = snapshot("OBSERVATION_FAILED")
                        raise ValueError("F02_DATABASE_SESSION_OBSERVATION_FAILED")
                    btype = row.get("backend_type")
                    cnt = row.get("count")
                    if not isinstance(btype, str) or not btype.strip():
                        self.last_session_drain = snapshot("UNKNOWN_TYPE")
                        raise ValueError("F02_DATABASE_SESSION_TYPE_UNKNOWN")
                    if type(cnt) is not int or cnt <= 0:
                        self.last_session_drain = snapshot("OBSERVATION_FAILED")
                        raise ValueError("F02_DATABASE_SESSION_OBSERVATION_FAILED")
                    if btype == "client backend":
                        client_count += cnt
                    elif btype == "autovacuum worker":
                        autovacuum_count += cnt
                    elif btype in KNOWN_OTHER_BACKEND_TYPES:
                        other_count += cnt
                    else:
                        self.last_session_drain = snapshot("UNKNOWN_TYPE")
                        raise ValueError("F02_DATABASE_SESSION_TYPE_UNKNOWN")
                total = client_count + autovacuum_count + other_count
                max_client = max(max_client, client_count)
                max_autovacuum = max(max_autovacuum, autovacuum_count)
                max_other = max(max_other, other_count)
                max_total = max(max_total, total)
                if clock() >= drain_deadline:
                    self.last_session_drain = snapshot("TIMEOUT")
                    raise ValueError("F02_DATABASE_SESSION_DRAIN_TIMEOUT")
                if total == 0:
                    zero_confirmations += 1
                    if zero_confirmations >= DB_SESSION_DRAIN_ZERO_CONFIRMATIONS:
                        if clock() >= drain_deadline:
                            self.last_session_drain = snapshot("TIMEOUT")
                            raise ValueError("F02_DATABASE_SESSION_DRAIN_TIMEOUT")
                        self.last_session_drain = snapshot("CONFIRMED")
                        return self.last_session_drain
                else:
                    zero_confirmations = 0
                now = clock()
                if now >= drain_deadline:
                    self.last_session_drain = snapshot("TIMEOUT")
                    raise ValueError("F02_DATABASE_SESSION_DRAIN_TIMEOUT")
                sleep(min(DB_SESSION_DRAIN_POLL_SECONDS, drain_deadline - now))
        finally:
            DOCKER_DEADLINE.reset(token)

    def cleanup(self, deadline, guard):
        """New PG connection plus repeated exact-container exit/security observations."""
        require(time.monotonic()+40 < deadline, "F02_EXIT_BUDGET")
        intent = json.loads(self.output.with_suffix(".db-created.json").read_text())
        result = json.loads(self.output.read_text())
        if self.config.get("lease_name"):
            from scripts.factor02_wave_launcher import verify_result_equivalence

            verify_result_equivalence(self.config, self.evidence, result)
        terminal = json.loads(self.output.with_suffix(".executor-final.json").read_text())
        require(terminal["run_id"] == self.config["run_id"]
                and terminal["harness_sha"] == self.config["harness_sha"],
                "F02_TERMINAL_IDENTITY")
        first, _ = self.inspected()
        require(self.finished() and first["State"]["ExitCode"] == 0, "F02_EXECUTOR_UNCONFIRMED")
        time.sleep(1)
        second, _ = self.inspected()
        require(second["State"] == first["State"] and self.finished(),
                "F02_EXECUTOR_UNCONFIRMED")
        require(intent["app_id"] == self.config["app_id"]
                and intent["pg_id"] == self.config["pg_id"], "F02_DATABASE_OWNERSHIP")
        require(self.root_id is not None, "F02_ROOT_IDENTITY")
        session_drain = self._drain_database_sessions(intent["database"], deadline)
        facts = json.loads(self.query("SELECT json_build_object('name',current_database(),"
            "'db_bytes',pg_database_size(current_database()),"
            "'oid',d.oid::bigint,'owner',r.rolname,'marker',"
            "current_setting('v14.test_instance',true),"
            "'system_identifier',(SELECT system_identifier::text FROM pg_control_system()),"
            "'sessions',(SELECT count(*) FROM pg_stat_activity WHERE datname=current_database() "
            "AND pid<>pg_backend_pid()),'prepared_transactions',(SELECT count(*) FROM "
            "pg_prepared_xacts WHERE database=current_database()),'job_status',"
            f"(SELECT status FROM public.job_run WHERE id='{self.root_id}'::uuid),"
            "'publication',(SELECT state FROM public.data_publication WHERE "
            f"job_id='{self.root_id}'::uuid)) FROM pg_database d JOIN pg_roles r "
            "ON d.datdba=r.oid WHERE d.datname=current_database()", intent["database"]))
        terminal_sample_started = time.monotonic()
        host = host_preflight(self.config["vhdx"], self.evidence, self.fallback, launch=False)
        if "physical_disks" in self.config:
            from scripts.factor02_wave_launcher import physical_disks

            require(physical_disks(self.config["vhdx"], self.evidence, self.fallback)
                    == self.config["physical_disks"], "F02_PHYSICAL_DISK_CHANGED")
        pg_metrics = parse_cgroup(docker("exec", self.config["pg_id"], "cat",
            "/sys/fs/cgroup/memory.peak", "/sys/fs/cgroup/cpu.stat",
            "/sys/fs/cgroup/memory.events").splitlines())
        pg_free = docker("exec", self.config["pg_id"], "df", "-B1", "--output=avail",
                         "/var/lib/postgresql/data").splitlines()
        require(len(pg_free) == 2 and pg_free[1].strip().isdigit()
                and int(pg_free[1]) >= 8*GIB, "F02_FILESYSTEM_SPACE")
        db_bytes = facts.pop("db_bytes")
        files = list(self.evidence.rglob("*"))
        require(all(not p.is_symlink() for p in files)
                and sum(p.stat().st_size for p in files if p.is_file()) < 256*1024**2,
                "F02_EVIDENCE_BUDGET")
        require(time.monotonic()-terminal_sample_started <= 10, "F02_SAMPLE_STALE")
        guard.check_terminal(host, terminal, pg_metrics, db_bytes,
                             result["root_measurement"]["wall_seconds"], now=time.monotonic())
        proof = dict(app_id=self.config["app_id"], run_id=self.config["run_id"],
                     container_exited=True, exit_code=0, private_pid_namespace=True,
                     no_escape_mounts=True, runtime_scope_closed=True, supervisor_healthy=True)
        # Docker's exited private PID namespace + no-escape contract is required
        # jointly with final commit and a fresh physical/database/session proof.
        receipt = dict(result["factor02"], app_id=self.config["app_id"])
        write_new(self.output.with_suffix(".exit-proof.json"),
                  dict(execution=proof, database=facts, session_drain=session_drain,
                       db_bytes=db_bytes, terminal_app=terminal, terminal_pg=pg_metrics,
                       terminal_host=host, pg_filesystem_free=int(pg_free[1])))

        def drop(name, oid, owner):
            require(owner == "factor02_owner" and type(oid) is int, "F02_DATABASE_OWNER")
            require(time.monotonic()+10 < deadline, "F02_EXIT_BUDGET")
            self.query(f'DROP DATABASE "{name}"', "factor02_control_test")

        cleanup_after_exit(intent, receipt, proof, facts, drop)
        absent = self.query("SELECT count(*) FROM pg_database WHERE datname="
                            f"'{intent['database']}' OR oid={intent['oid']}",
                            "factor02_control_test")
        require(absent == "0", "F02_DROP_UNCONFIRMED")
        return "CONFIRMED_OWNED_DATABASE_ABSENT"


def open_wave(evidence, host):
    require(not (Path(evidence)/"wave.blocked.json").exists(), "F02_WAVE_BLOCKED")
    require(not (Path(evidence)/"wave.json").exists(), "F02_WAVE_EXISTS")
    value = dict(started_monotonic=time.monotonic(), started_epoch=time.time(),
                 logical=host["logical"], allocated=host["allocated"], identity=host["identity"])
    if "execution_mode" in host:
        value.update(execution_mode=host["execution_mode"], budget_seconds=host["budget_seconds"])
    write_new(Path(evidence)/"wave.json", value)
    return value


def verify_wave_inventory(config, evidence):
    """Read only this wave's labels; never affect any existing unrelated resource."""
    claims = [json.loads((Path(evidence)/f"claim-{i}.json").read_text())
              for i in range(1, config["arm_index"]+1)]
    require(all(v["pg_id"] == config["pg_id"] and v["wave_id"] == config["wave_id"]
                for v in claims), "F02_MULTIPLE_PG")
    apps = {v["app_id"] for v in claims}
    runs = {v["run_id"] for v in claims}
    max_arms = (
        12
        if config.get("execution_mode")
        in {
            "factor03-compare", "factor04-compare", "factor05-compare",
            "factor06-compare", "factor08-compare",
        }
        else 9
    )
    require(len(apps) == len(runs) == len(claims) <= max_arms, "F02_ATTEMPT_ID_REUSED")
    options = ("--no-trunc", "--filter", "label=space.factor02.wave="+config["wave_id"],
               "--format", "{{.ID}}")
    owned = set(docker("ps", "--all", *options).splitlines())
    running = set(docker("ps", *options).splitlines())
    require(owned == apps | {config["pg_id"]}
            and running == {config["pg_id"], config["app_id"]}, "F02_CONTAINER_COUNT")


def monitor(config, evidence, fallback, output):
    wave = json.loads((Path(evidence)/"wave.json").read_text(encoding="utf-8"))
    deadline = config.get("arm_deadline_monotonic")
    limit = wave["started_monotonic"]+8*3600
    if type(deadline) in (float, int) and math.isfinite(deadline):
        limit = min(limit, deadline)
    token = DOCKER_DEADLINE.set(min(DOCKER_DEADLINE.get() or float("inf"), limit))
    stage_token = ADMISSION_STAGE.set("UNKNOWN")
    targets_token = DOCKER_TARGETS.set({"APP": config.get("app_id"), "PG": config.get("pg_id")})
    failures_token = DOCKER_FAILURES.set([])
    pending_token = OWNED_LEASE_PENDING.set({})
    try:
        return monitor_arm(config, evidence, fallback, output)
    finally:
        OWNED_LEASE_PENDING.reset(pending_token)
        DOCKER_DEADLINE.reset(token)
        ADMISSION_STAGE.reset(stage_token)
        DOCKER_TARGETS.reset(targets_token)
        DOCKER_FAILURES.reset(failures_token)


def monitor_arm(config, evidence, fallback, output):
    """One arm only; provisioning stays an explicit normal Docker operation."""
    wave = json.loads((Path(evidence)/"wave.json").read_text(encoding="utf-8"))
    index = config["arm_index"]
    is_compare = config.get("execution_mode") in {
        "factor03-compare", "factor04-compare", "factor05-compare",
        "factor06-compare", "factor08-compare",
    }
    if is_compare:
        require(type(index) is int and 1 <= index <= 12, "F02_ARM_COUNT")
        expected = "Small" if index <= 6 else "Medium"
        require(config.get("optimization_mode") in {"OFF", "ON"}, "F02_EXECUTION_CONFIG")
    else:
        require(type(index) is int and 1 <= index <= 9, "F02_ARM_COUNT")
        expected = ("Smoke", "Small", "Medium")[(index-1)//3]
    require(not any((Path(p)/"wave.blocked.json").exists() for p in (evidence, fallback)),
            "F02_WAVE_BLOCKED")
    duration = {"Smoke": 1800, "Small": 2700, "Medium": 4500}[expected]
    canonical_output = Path(evidence)/f"supervisor-{index}.json"
    started = config.get("arm_started_monotonic")
    samples = 0
    lease_path = Path(evidence)/config.get("lease_name", "lease.json")
    lease_pattern = (
        r"lease(?:-(?:[1-9]|1[0-2]))?\.json" if is_compare else r"lease(?:-[1-9])?\.json"
    )
    require(lease_path.parent == Path(evidence) and re.fullmatch(
        lease_pattern, lease_path.name), "F02_LEASE_PATH")

    def emit(value):
        nonlocal samples
        ADMISSION_STAGE.set("INITIAL_EVIDENCE")
        write_new(Path(evidence)/f"sample-{index}-{samples:05d}.json", value)
        samples += 1
        lease["observed_epoch"] = time.time()
        ADMISSION_STAGE.set("INITIAL_LEASE")
        renew_lease(lease_path, lease)

    lease = None
    try:
        ADMISSION_STAGE.set("WAVE_VALIDATION")
        require(abs((time.monotonic()-wave["started_monotonic"])
                    - (time.time()-wave["started_epoch"])) <= 5, "F02_WAVE_CLOCK_CHANGED")
        require(config["scale"] == expected, "F02_ARM_ORDER")
        for previous in range(1, index):
            prior = json.loads((Path(evidence)/f"supervisor-{previous}.json").read_text())
            require(prior["status"] == "COMPLETE" and prior["cleanup"]
                    == "CONFIRMED_OWNED_DATABASE_ABSENT", "F02_PREVIOUS_ARM_INCOMPLETE")
        end = config.get("arm_deadline_monotonic")
        require(all(type(v) in (float, int) and math.isfinite(v) for v in (started, end))
                and wave["started_monotonic"] <= started <= time.monotonic()
                and end == started+duration and end < wave["started_monotonic"]+8*3600
                and abs(config["hard_deadline_epoch"]
                        -(wave["started_epoch"]+end-wave["started_monotonic"]-1)) < .01,
                "F02_HARD_DEADLINE")
        require(time.monotonic()+330 < end,
                "F02_INSUFFICIENT_REMAINING_BUDGET")
        require(Path(output) == canonical_output, "F02_OUTPUT_PATH")
        ADMISSION_STAGE.set("CLAIM")
        write_new(Path(evidence)/f"claim-{index}.json", config)
        ADMISSION_STAGE.set("OBSERVER_SETUP")
        observer = LiveObservation(config, evidence, fallback)
        ADMISSION_STAGE.set("WAVE_INVENTORY")
        verify_wave_inventory(config, evidence)
        ADMISSION_STAGE.set("UNKNOWN")
        first = observer.collect()
        ADMISSION_STAGE.set("RESOURCE_GUARD")
        guard = ResourceGuard(expected, first, wave_started=wave["started_monotonic"],
                              arm_started=started, wave_growth_start=wave)
        guard.check(first, now=time.monotonic(), preflight=True)
        lease = dict(observer.execution_expected.values(), state="ADMITTED")
        require(0 < lease["hard_deadline_epoch"]-time.time()
                <= DOCKER_DEADLINE.get()-time.monotonic(), "F02_HARD_DEADLINE")
        emit(first)
    except Exception as exc:
        stage = ADMISSION_STAGE.get()
        result = dict(status="UNCONFIRMED", cleanup="RETAINED", arm_index=index,
                      run_id=config["run_id"], **safe_failure(exc, stage),
                      failure_stage=stage if stage in FAILURE_STAGES else "UNKNOWN",
                      reason="F02_INITIAL_ADMISSION_FAILED")
        if DOCKER_FAILURES.get():
            result["docker_failures"] = list(DOCKER_FAILURES.get())
        # Attempt every protection independently; a failed write cannot skip
        # blocking/receipt persistence. Never claim a revocation was confirmed
        # when storage failed; the executor's existing stale-lease watchdog stays.
        try:
            revoke_payload = (dict(lease, state="REVOKED", observed_epoch=time.time())
                              if lease is not None
                              else dict(state="REVOKED", run_id=config["run_id"]))
            renew_lease(lease_path, revoke_payload)
            result["lease_revocation"] = "CONFIRMED"
        except Exception:
            result["lease_revocation"] = "UNCONFIRMED"
        try:
            blocked = persist_result(Path(evidence)/"wave.blocked.json", fallback, result)
            result["wave_closure"] = (
                "UNCONFIRMED" if blocked.get("primary_output_failed") else "CONFIRMED")
        except Exception:
            result["wave_closure"] = "UNCONFIRMED"
        try:
            result = persist_result(canonical_output, fallback, result)
            result["receipt_persistence"] = (
                "FALLBACK_CONFIRMED" if result.get("primary_output_failed")
                else "PRIMARY_CONFIRMED")
        except Exception:
            result["receipt_persistence"] = "UNCONFIRMED"
        return result
    result = observe_loop(guard, observer.collect, emit, observer.cancel, observer.stop,
                          executor_finished=observer.finished)
    result.update(arm_index=index, run_id=config["run_id"], samples=samples,
                  elapsed_seconds=time.monotonic()-started,
                  observer_sql_calls=observer.observer_sql_calls)
    lease.update(state="REVOKED", observed_epoch=time.time())
    try:
        renew_lease(lease_path, lease)
        result["lease_revocation"] = "CONFIRMED"
    except Exception as exc:
        result["lease_revocation"] = "UNCONFIRMED"
        result["lease_revocation_failure"] = safe_failure(exc, "FINAL_EXIT")
        result["status"] = "UNCONFIRMED"
        result["cleanup"] = "RETAINED"
        result.setdefault("reason", "F02_LEASE_REVOCATION_FAILED")
    if (result["status"] == "EXIT_REQUIRES_VERIFICATION"
            and result.get("lease_revocation") == "CONFIRMED"):
        cleanup_started = time.monotonic()
        try:
            result["cleanup"] = observer.cleanup(min(end, DOCKER_DEADLINE.get()), guard)
            result["status"] = "COMPLETE"
        except Exception as exc:
            result.update(
                status="UNCONFIRMED",
                cleanup="RETAINED",
                error_class=type(exc).__name__,
                cleanup_failure=safe_failure(exc, "FINAL_EXIT"),
            )
            if getattr(observer, "last_session_drain", None) is not None:
                result["session_drain"] = dict(observer.last_session_drain)
        result["cleanup_seconds"] = time.monotonic()-cleanup_started
    if result["status"] != "COMPLETE" and not result.get("forced_stop_observed"):
        try:
            result["app_exited_observed"] = bool(observer.finished())
        except Exception:
            result["app_exited_observed"] = False
    result.update(elapsed_seconds=time.monotonic()-started,
                  observer_sql_calls=observer.observer_sql_calls)
    if DOCKER_FAILURES.get():
        result["docker_failures"] = list(DOCKER_FAILURES.get())
    try:
        result = persist_result(output, fallback, result)
        if result.get("primary_output_failed"):
            result["receipt_persistence"] = "FALLBACK_CONFIRMED"
    except Exception:
        result["status"] = "UNCONFIRMED"
        if result.get("cleanup") == "NOT_ATTEMPTED":
            result["cleanup"] = "RETAINED"
        result["receipt_persistence"] = "UNCONFIRMED"
    if result["status"] != "COMPLETE":
        try:
            blocked = persist_result(Path(evidence)/"wave.blocked.json", fallback, result)
            if blocked.get("primary_output_failed"):
                result["wave_closure"] = "UNCONFIRMED"
        except Exception:
            result["wave_closure"] = "UNCONFIRMED"
    return result


def write_new(path, value):
    guard = OUTPUT_GUARD.get()
    if guard is not None:
        guard(path)
    measurement_write_new(path, value)
    if guard is not None:
        guard(path)


def persist_result(output, fallback, result, *, writer=None):
    """One exclusive primary attempt, then the admitted independent fallback volume."""
    writer = writer if writer is not None else (RESULT_WRITER.get() or write_new)
    try:
        writer(output, result)
        return result
    except OSError as exc:
        retained = dict(result, status="UNCONFIRMED", primary_output_failed=True)
        code = getattr(exc, "persistence_code", None)
        if code in OUTPUT_ERROR_CODES:
            retained["primary_error_code"] = code
        writer(Path(fallback)/Path(output).name, retained)
        return retained


def _lease_file_identity(path):
    info = path.lstat()
    require(
        stat.S_ISREG(info.st_mode)
        and not stat.S_ISLNK(info.st_mode)
        and not getattr(info, "st_file_attributes", 0) & 0x400,
        "F02_LEASE_LINK",
    )
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns


def _check_existing_lease(path, value):
    require(isinstance(value, dict), "F02_LEASE_CONFIRM_FAILED")
    state = value.get("state")
    require(state in {"ADMITTED", "REVOKED"}, "F02_LEASE_CONFIRM_FAILED")
    run_id = value.get("run_id")
    require(isinstance(run_id, str) and bool(run_id.strip()), "F02_EXECUTION_IDENTITY_CHANGED")
    if not path.exists():
        return
    ident = _lease_file_identity(path)
    require(ident[2] <= 65536, "F02_LEASE_CONFIRM_FAILED")
    try:
        existing = json.loads(path.read_bytes().decode("utf-8"))
    except (OSError, UnicodeDecodeError, ValueError):
        raise ValueError("F02_LEASE_CONFIRM_FAILED") from None
    require(isinstance(existing, dict), "F02_LEASE_CONFIRM_FAILED")
    existing_state = existing.get("state")
    existing_run_id = existing.get("run_id")
    require(existing_state in {"ADMITTED", "REVOKED"}, "F02_LEASE_CONFIRM_FAILED")
    require(isinstance(existing_run_id, str) and bool(existing_run_id.strip()),
            "F02_EXECUTION_IDENTITY_CHANGED")
    require(existing_run_id == run_id, "F02_EXECUTION_IDENTITY_CHANGED")
    if state != "REVOKED":
        require(existing_state != "REVOKED", "F02_LEASE_REVOKED")
    for key in LEASE_IDENTITY_FIELDS:
        if key in existing or key in value:
            require(key in existing and key in value and existing[key] == value[key],
                    "F02_EXECUTION_IDENTITY_CHANGED")


def _cleanup_owned_pending(pending, guard, expected_id, owned_map):
    try:
        if not pending.exists() or pending.is_symlink():
            return
        if guard is not None:
            guard(pending)
        actual = _lease_file_identity(pending)[:2]
        if expected_id is not None and actual != expected_id:
            return
        try:
            pending.unlink()
            if owned_map is not None:
                owned_map.pop(pending, None)
        except OSError:
            if owned_map is not None:
                owned_map[pending] = actual
    except Exception:
        pass  # Cleanup failure must never replace the primary lease error.


def renew_lease(path, value):
    """Only replace this supervisor's own live lease, never an immutable result."""
    path = Path(path)
    require(not path.is_symlink(), "F02_LEASE_LINK")
    guard = OUTPUT_GUARD.get()
    if guard is not None:
        guard(path)
    _check_existing_lease(path, value)
    pending = path.with_suffix(".pending")
    require(not pending.is_symlink(), "F02_LEASE_LINK")
    owned_map = OWNED_LEASE_PENDING.get()
    if pending.exists():
        expected_stuck = owned_map.get(pending) if owned_map is not None else None
        require(expected_stuck is not None, "F02_LEASE_PENDING_UNKNOWN")
        if guard is not None:
            guard(pending)
        require(_lease_file_identity(pending)[:2] == expected_stuck, "F02_LEASE_PENDING_UNKNOWN")
        pending.unlink()
        owned_map.pop(pending, None)
    created_by_us = False
    replaced = False
    pending_ident = None
    try:
        try:
            write_new(pending, value)
        except FileExistsError:
            raise
        except Exception:
            if pending.exists():
                _cleanup_owned_pending(pending, guard, None, owned_map)
            raise
        created_by_us = True
        pending_ident = _lease_file_identity(pending)
        started = time.monotonic()
        delays = (0.01, 0.02, 0.04, 0.08, 0.16, 0.25)
        for attempt in range(len(delays) + 1):
            if guard is not None:
                guard(path)
                guard(pending)
            require(not path.is_symlink() and not pending.is_symlink(), "F02_LEASE_LINK")
            require(_lease_file_identity(pending) == pending_ident,
                    "F02_EXECUTION_IDENTITY_CHANGED")
            if attempt > 0:
                require(not (path.parent / "cancel.request").exists(), "F02_USER_CANCEL")
                deadline = DOCKER_DEADLINE.get()
                require(deadline is None or time.monotonic() < deadline, "F02_DEADLINE")
                hard = value.get("hard_deadline_epoch")
                if type(hard) in (int, float) and math.isfinite(hard):
                    require(time.time() < hard, "F02_HARD_DEADLINE")
                observed = value.get("observed_epoch")
                if (value.get("state") != "REVOKED" and type(observed) in (int, float)
                        and math.isfinite(observed)):
                    require(0 <= time.time() - observed <= 5, "F02_SAMPLE_STALE")
                require(time.monotonic() - started <= 1.0, "F02_SAMPLE_STALE")
            _check_existing_lease(path, value)
            try:
                os.replace(pending, path)
                replaced = True
                break
            except PermissionError as exc:
                transient = getattr(exc, "winerror", None) in {5, 32}
                if not transient or attempt >= len(delays):
                    raise
                deadline = DOCKER_DEADLINE.get()
                rem_budget = 1.0 - (time.monotonic() - started)
                rem_deadline = (deadline - time.monotonic()) if deadline is not None else rem_budget
                wait = min(delays[attempt], rem_budget, rem_deadline)
                if wait <= 0:
                    raise
                time.sleep(wait)
    finally:
        if created_by_us and not replaced:
            _cleanup_owned_pending(
                pending, guard, pending_ident[:2] if pending_ident else None, owned_map
            )
    if guard is not None:
        guard(path)
    post_ident = _lease_file_identity(path)
    require(post_ident[:2] == pending_ident[:2] and post_ident[2] <= 65536,
            "F02_LEASE_CONFIRM_FAILED")
    try:
        confirmed = json.loads(path.read_bytes().decode("utf-8"))
        expected = json.loads(json.dumps(value, allow_nan=False))
    except (OSError, UnicodeDecodeError, ValueError):
        raise ValueError("F02_LEASE_CONFIRM_FAILED") from None
    require(confirmed == expected, "F02_LEASE_CONFIRM_FAILED")


def observe_loop(guard, collect, emit, cancel, stop, *, clock=time.monotonic,
                 sleep=time.sleep, executor_finished=lambda: False):
    """Failure sticky; cancellation has <=330s and cannot extend hard deadlines.

    Callbacks are the exact run's adapter, not permission to affect other jobs.
    Offline tests exercise the same state machine used by the live supervisor.
    """
    deadline = min(guard.wave_started+8*3600, guard.arm_started+guard.arm_limit)
    error = None
    primary_failure = None
    observed = False
    while True:
        began = clock()
        if observed:
            try:
                if executor_finished():
                    return {"status": "EXIT_REQUIRES_VERIFICATION", "cleanup": "NOT_ATTEMPTED"}
            except Exception as exc:
                primary_failure = dict(
                    safe_failure(exc, ADMISSION_STAGE.get()),
                    failure_stage=ADMISSION_STAGE.get()
                    if ADMISSION_STAGE.get() in FAILURE_STAGES else "UNKNOWN",
                )
                error = "F02_OBSERVATION_FAILED"
                break
        if began >= deadline-330:
            error = "F02_DEADLINE"
            break
        try:
            try:
                sample = collect()
            except Exception as exc:
                diagnostic = safe_failure(exc, ADMISSION_STAGE.get()).get("docker_failure")
                # App may exit normally between inspect and its resource exec.
                # Discard this incomplete sample; only the existing independent
                # terminal checks can confirm exit, resources, commit and output.
                # Never apply this to guard/output failures or a lost PG/daemon.
                if (observed and type(exc) is ValueError
                        and exc.args == ("F02_DOCKER_UNAVAILABLE",) and diagnostic
                        and diagnostic["failure_stage"] == "CONTAINER_RESOURCES"
                        and diagnostic["target_role"] == "APP"
                        and diagnostic["docker_operation"] in {
                            "exec_cgroup_cat", "top_rss", "exec_df"}
                        and type(diagnostic["return_code"]) is int
                        and (
                            (diagnostic["stderr_class"] == "CONTAINER_NOT_RUNNING"
                             and diagnostic["return_code"] != 0)
                            or (diagnostic["stderr_class"] == "OTHER"
                                and diagnostic.get("stderr_bytes") == 0
                                and diagnostic["return_code"] == 137)
                        )
                        and 0 <= clock()-began <= 10 and clock() < deadline-330
                        and executor_finished()):
                    return {"status": "EXIT_REQUIRES_VERIFICATION", "cleanup": "NOT_ATTEMPTED"}
                raise
            require(clock()-began <= 10, "F02_SAMPLE_STALE")
            guard.check(sample, now=clock())
            emit(sample)  # Failed evidence output also enters the stop path.
            observed = True
            if executor_finished():
                return {"status": "EXIT_REQUIRES_VERIFICATION", "cleanup": "NOT_ATTEMPTED"}
        except Exception as exc:
            stage = ADMISSION_STAGE.get()
            failure = safe_failure(exc, stage)
            primary_failure = dict(
                failure, failure_stage=stage if stage in FAILURE_STAGES else "UNKNOWN"
            )
            error = failure["error_code"]
            if error not in SAFE_ERROR_CODES:
                error = "F02_OBSERVATION_FAILED"
            break
        sleep(max(0, 5-(clock()-began)))
    # Never return a successful measurement, even when cancellation exits cleanly.
    stop_started = clock()
    try:
        cancel(error)
    except Exception:
        pass  # Preserve primary reason, failed cancellation is not an exit proof.
    critical = error not in {"F02_USER_CANCEL", "F02_ROOT_TIMEOUT", "F02_DEADLINE"}
    # Reserve 10s for the final sample and 45s for exact-ID checks/finite stop.
    grace = clock() if critical else min(deadline-55, stop_started+275)
    secondary = None
    while clock() < grace:
        began = clock()
        try:
            if executor_finished():
                extra = {"primary_failure": primary_failure} if primary_failure else {}
                return {"status": "FAILED", "reason": error, "cleanup": "RETAINED", **extra}
            sample = collect()
            require(clock()-began <= 10, "F02_SAMPLE_STALE")
            # Only expected soft timeout/cancel is ignored; emergency and hard
            # budgets, heartbeat, fresh evidence and identity stay enforced.
            guard.check(sample, now=clock(), stopping=True)
            emit(sample)
        except Exception as exc:
            secondary = safe_failure(exc, ADMISSION_STAGE.get())["error_code"]
            if secondary not in SAFE_ERROR_CODES:
                secondary = "F02_OBSERVATION_FAILED"
            break
        sleep(max(0, min(5, grace-clock())))
    token = DOCKER_DEADLINE.set(min(DOCKER_DEADLINE.get() or float("inf"),
                                   deadline, stop_started+330))
    try:
        try:
            stopped = stop(error)
        except Exception:
            stopped = False
    finally:
        DOCKER_DEADLINE.reset(token)
    extra = {"primary_failure": primary_failure} if primary_failure else {}
    return {"status": "UNCONFIRMED", "reason": error, "forced_stop_observed": stopped,
            "secondary_reason": secondary, "cleanup": "RETAINED", **extra}


def cleanup_after_exit(intent, receipt, execution, fresh_database_facts, drop):
    from scripts.factor02_measurement import cleanup_permitted

    cleanup_permitted(intent, receipt, execution, fresh_database_facts)
    # A failed/unknown DROP is never retried here, and FORCE is never used.
    drop(intent["database"], intent["oid"], intent["owner"])
    return "DROP_ACKNOWLEDGED_REQUIRES_ABSENCE_CHECK"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--preflight", action="store_true")
    modes.add_argument("--monitor", type=Path)
    parser.add_argument("--begin-wave", action="store_true")
    parser.add_argument("--vhdx", type=Path)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--fallback", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.monitor:
        require(not args.begin_wave, "F02_CONFLICTING_MODE")
        result = monitor(json.loads(args.monitor.read_text()), args.evidence,
                         args.fallback, args.output)
        print(json.dumps(result))
        return 0 if result["status"] == "COMPLETE" else 2
    result = {"schema": "factor02.preflight.v1", "business_sha": BASE,
              "status": "RESOURCE_DEFERRED", "root_attempts": 0,
              "wave_started": False, "wave_persistence": "NOT_CREATED",
              "resources_created": 0}
    wave_path = args.evidence/"wave.json"
    existed = wave_path.exists()
    if existed:
        result["wave_persistence"] = "EXISTING"
    try:
        from scripts.diagnostics.factor_recovery_r6_host_disk_guard import discover_vhdx

        # Check the engine first; do not reinterpret a missing pipe as permission to start it.
        docker("info", "--format", "{{.OSType}}")
        path = discover_vhdx(args.vhdx)
        result["host"] = host_preflight(path, args.evidence, args.fallback)
        if args.begin_wave:
            require(not (args.fallback/"wave.blocked.json").exists(), "F02_WAVE_BLOCKED")
            open_wave(args.evidence, result["host"])
            result.update(wave_started=True, wave_persistence="CREATED")
        # This read-only stage never substitutes for App/PG inspect + live supervision.
        result["status"] = "HOST_READY_CONTAINER_ADMISSION_PENDING"
    except Exception as exc:
        result.update(safe_failure(exc))
        if args.begin_wave and not existed and wave_path.exists():
            # A torn/uncertain write reserves the path too. Do not retry, remove,
            # or silently assign a new clock after an unacknowledged persistence.
            result.update(wave_started=None, wave_persistence="UNCONFIRMED")
    result["wave_present"] = wave_path.exists()
    try:
        write_new(args.output, result)
    except Exception:
        result.update(error_code="F02_PREFLIGHT_RECEIPT_FAILED", receipt_persisted=False)
        print(json.dumps({k: v for k, v in result.items() if k != "host"}))
        return 2
    print(json.dumps({k: v for k, v in result.items() if k != "host"}))
    return 0 if result["status"] != "RESOURCE_DEFERRED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
