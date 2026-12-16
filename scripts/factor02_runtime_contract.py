"""FACTOR-02 launch/identity contract; reviewed synthetic-baseline policy only.

No Docker operations, leases, databases or business imports occur in this module.
The host prepares identity after create and before start; the App only reads it.
Trust covers configuration mistakes, not a malicious host administrator.
"""

import hashlib
import json
import math
import ntpath
import os
import re
import stat
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

BUSINESS_SHA = "4f78d02035c55c33bba5f46cbf16a154c1b2ff87"
FACTOR03_ALLOWED_BUSINESS_PATHS = frozenset({
    "backend/app/core/config.py",
    "backend/app/services/calculation_policy.py",
    "backend/app/services/data_publication.py",
    "backend/app/services/factors/service.py",
})
FACTOR08_ALLOWED_BUSINESS_PATHS = FACTOR03_ALLOWED_BUSINESS_PATHS | frozenset({
    "backend/app/services/factors/engine.py",
    "backend/app/services/opportunity/engine.py",
    "backend/app/services/opportunity/service.py",
    "backend/app/services/trend/engine.py",
    "backend/app/services/trend/service.py",
})
COMPARE_MODES = frozenset({
    "factor03-compare", "factor04-compare", "factor05-compare", "factor06-compare",
    "factor08-compare",
})
IDENTITY_PATH = "/run/factor02-identity/identity.json"
CANDIDATE_POLICY = {
    "schema": "factor02.image-policy.v3",
    "APP": "sha256:449a25e242f2714e6bd71dba96449018f401d31642223f4e4b158c351b50f696",
    "PG": "sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536",
    "platform": "linux/amd64", "app_user": "10001:10001",
    "working_dir": "/workspace", "approval": "PENDING_REVIEW",
    "readiness": "physical-PG17-plus-full-collect-plus-ResourceGuard-plus-lease",
    "app_limits": {"cpus": 2, "memory_bytes": 4*1024**3, "swap_extra_bytes": 0,
                   "read_only_root": True, "cap_drop": ["ALL"],
                   "no_new_privileges": True, "pid": "private", "cgroup": "private",
                   "ports": [], "network": "container:exact-owned-pg",
                   "mounts": {"/workspace": "RO", "/run/factor02-identity": "RO",
                              "/evidence": "RW", "/tmp": "bounded-tmpfs"}},
    "pg_limits": {"cpus": 2, "memory_bytes": 3*1024**3, "swap_extra_bytes": 0,
                  "network": "none", "ports": [], "volume": "new-exclusive-owned",
                  "shared_buffers": 512*1024**2, "work_mem": 4*1024**2,
                  "max_connections": 20, "autovacuum": "on"},
    "credentials": "new-synthetic-only-password-file-RO-never-in-argv-or-evidence",
    "pg_readiness": "bounded-local-psql-physical-id-marker-settings-database-allowlist",
    "app_environment": "fixed-PYTHONPATH-no-env-file-six-flags-false",
    "lease_lifecycle": "unique-immutable-arm-path-never-reuse-revoked-file",
}
# Only a reviewed source change can approve a policy. No CLI/env/config override.
APPROVED_POLICY_SHA256 = None
# Technical image/configuration pin. Owner intent is supplied by the task, not a file.
EXECUTION_POLICY_SHA256 = "14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c"
CONFIG_FIELDS = ("wave_id", "run_id", "harness_sha", "app_id", "pg_id",
                 "app_image", "pg_image", "scale", "output_name", "marker",
                 "system_identifier", "identity_host_dir", "source_host_dir",
                 "evidence_host_dir", "pg_volume", "hard_deadline_epoch",
                 "secret_host_dir", "lease_name", "physical_disks", "vhdx")
BINDINGS = ("wave_id", "run_id", "business_sha", "harness_sha", "app_id", "pg_id",
            "app_image", "pg_image", "policy_sha256", "execution_config_sha256",
            "marker", "system_identifier", "hard_deadline_epoch")


def require(value, code="F02_EXECUTION_IDENTITY"):
    if not value:
        raise ValueError(code)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode("utf-8")).hexdigest()


def policy_identity():
    return digest(CANDIDATE_POLICY)


def require_policy():
    require(EXECUTION_POLICY_SHA256 == policy_identity(), "F02_IMAGE_POLICY_HOLD")
    return policy_identity()


def configuration_identity(config):
    fields = {key: config[key] for key in CONFIG_FIELDS}
    if "execution_mode" in config:
        fields.update(execution_mode=config["execution_mode"],
                      source_fingerprint=config["source_fingerprint"])
    if "optimization_mode" in config:
        fields["optimization_mode"] = config["optimization_mode"]
    return digest(fields)


def command(config):
    stocks, months = {"Smoke": (10, 1), "Small": (50, 1), "Medium": (150, 3)}[config["scale"]]
    output = config["output_name"]
    require(re.fullmatch(r"[A-Za-z0-9_-]+\.json", output), "F02_OUTPUT_PATH")
    lease = config["lease_name"]
    mode = config.get("execution_mode")
    is_f03 = mode == "factor03-compare"
    is_f04 = mode == "factor04-compare"
    is_f05 = mode == "factor05-compare"
    is_f06 = mode == "factor06-compare"
    is_f08 = mode == "factor08-compare"
    is_compare = is_f03 or is_f04 or is_f05 or is_f06 or is_f08
    lease_pattern = r"lease-(?:[1-9]|1[0-2])\.json" if is_compare else r"lease-[1-9]\.json"
    require(re.fullmatch(lease_pattern, lease), "F02_LEASE_PATH")
    impl_sha = config["business_sha"] if is_compare else BUSINESS_SHA
    opt_mode = config.get("optimization_mode") if is_compare else None
    arm_name = "baseline"
    if is_f04:
        require(opt_mode in {"OFF", "ON"}, "F02_EXECUTION_CONFIG")
        arm_name = "cpu" if opt_mode == "ON" else "baseline"
    elif is_f05:
        require(opt_mode in {"OFF", "ON"}, "F02_EXECUTION_CONFIG")
        arm_name = "cpu-input-reuse" if opt_mode == "ON" else "cpu"
    elif is_f06 or is_f08:
        require(opt_mode in {"OFF", "ON"}, "F02_EXECUTION_CONFIG")
        arm_name = "cpu"
    argv = ["python", "-m", "scripts.business_recalc_measure", "--factor-02", "--arm",
            arm_name, "--stocks", str(stocks), "--months", str(months),
            "--implementation-sha", impl_sha, "--run-id", config["run_id"],
            "--supervisor-lease", "/evidence/" + lease, "--execution-identity", IDENTITY_PATH,
            "--output", "/evidence/" + output]
    if is_f03:
        require(opt_mode in {"OFF", "ON"}, "F02_EXECUTION_CONFIG")
        argv.extend(["--source-verify-opt", opt_mode])
    elif is_f04:
        argv.extend(["--source-verify-opt", "ON", "--factor-cpu-opt", opt_mode])
    elif is_f05:
        argv.extend([
            "--source-verify-opt", "ON", "--factor-cpu-opt", "ON",
            "--factor-input-reuse-opt", opt_mode,
        ])
    elif is_f06:
        argv.extend([
            "--source-verify-opt", "ON", "--factor-cpu-opt", "ON",
            "--factor-input-reuse-opt", "OFF", "--candidate-lookup-opt", opt_mode,
        ])
    elif is_f08:
        argv.extend([
            "--source-verify-opt", "ON", "--factor-cpu-opt", "ON",
            "--factor-input-reuse-opt", "OFF", "--candidate-lookup-opt", "OFF",
            "--recalc-latency-opt", opt_mode,
        ])
    return argv


def finite(value):
    return type(value) in (float, int) and math.isfinite(value)


@dataclass(frozen=True)
class TrustedIdentity:
    """Immutable scalar snapshot: never replaced by a renewed lease."""

    fields: tuple

    def values(self):
        return dict(self.fields)


def validate_identity(value):
    extra = set()
    if "execution_mode" in value:
        extra |= {"execution_mode", "source_fingerprint"}
        if value.get("execution_mode") in COMPARE_MODES:
            extra.add("optimization_mode")
    require(type(value) is dict and set(value) == set(BINDINGS) | extra)
    if extra:
        require(value["execution_mode"] in {"smoke", "baseline"} | COMPARE_MODES)
        require(type(value["source_fingerprint"]) is str
                and re.fullmatch(r"[0-9a-f]{64}", value["source_fingerprint"]))
    if value.get("execution_mode") in COMPARE_MODES:
        require(value.get("optimization_mode") in {"OFF", "ON"}, "F02_EXECUTION_CONFIG")
        require(type(value.get("business_sha")) is str
                and re.fullmatch(r"[0-9a-f]{40}", value["business_sha"])
                and value["business_sha"] == value.get("harness_sha"))
    else:
        require(value["business_sha"] == BUSINESS_SHA)
    for key in ("run_id", "wave_id", "marker"):
        require(type(value[key]) is str and str(UUID(value[key])) == value[key])
    for key, width in (("harness_sha", 40), ("app_id", 64), ("pg_id", 64),
                       ("policy_sha256", 64), ("execution_config_sha256", 64)):
        require(type(value[key]) is str and re.fullmatch(r"[0-9a-f]{"+str(width)+"}", value[key]))
    require(value["app_id"] != value["pg_id"])
    require(type(value["system_identifier"]) is str
            and re.fullmatch(r"[1-9][0-9]*", value["system_identifier"]))
    require(finite(value["hard_deadline_epoch"]))
    for key, role in (("app_image", "APP"), ("pg_image", "PG")):
        require(value[key] == CANDIDATE_POLICY[role], "F02_IMAGE_IDENTITY")
    require(value["policy_sha256"] == policy_identity(), "F02_IMAGE_POLICY_IDENTITY")
    require_policy()
    return TrustedIdentity(tuple(sorted(value.items())))


def identity_from_config(config):
    """Host-side adapter after exact IDs exist. Does not write or start anything."""
    disks = config["physical_disks"]
    require(type(disks) is list and len(disks) == 3
            and all(type(d) is str and re.fullmatch(r"[0-9a-f]{64}", d) for d in disks)
            and disks[2] not in disks[:2], "F02_PHYSICAL_DISK_IDENTITY")
    value = {key: config[key] for key in BINDINGS if key in config}
    if "execution_mode" in config:
        value.update(execution_mode=config["execution_mode"],
                     source_fingerprint=config["source_fingerprint"])
    if config.get("execution_mode") in COMPARE_MODES:
        value.update(
            business_sha=config["business_sha"],
            optimization_mode=config["optimization_mode"],
            policy_sha256=require_policy(),
            execution_config_sha256=configuration_identity(config),
        )
    else:
        value.update(business_sha=BUSINESS_SHA, policy_sha256=require_policy(),
                     execution_config_sha256=configuration_identity(config))
    return validate_identity(value)


def _pairs(pairs):
    value = {}
    for key, item in pairs:
        require(key not in value, "F02_IDENTITY_JSON")
        value[key] = item
    return value


def read_identity(path):
    """Bounded no-link read tied to one file identity, on host or in the App."""
    path = Path(path)
    require(path.is_absolute() and ".." not in path.parts, "F02_IDENTITY_PATH")
    for parent in (*reversed(path.parents), path):
        info = parent.lstat()
        require(not stat.S_ISLNK(info.st_mode)
                and not getattr(info, "st_file_attributes", 0) & 0x400, "F02_IDENTITY_LINK")
    before = path.lstat()
    require(stat.S_ISREG(before.st_mode) and before.st_size <= 65536, "F02_IDENTITY_FILE")
    with path.open("rb") as stream:
        held = os.fstat(stream.fileno())
        raw = stream.read(65537)
        after = os.fstat(stream.fileno())

    def identity(info):
        return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns

    require(len(raw) <= 65536 and identity(before) == identity(held)
            == identity(after) == identity(path.lstat()), "F02_IDENTITY_REPLACED")
    return validate_identity(json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs))


def verify_identity_mount(path):
    """A dedicated read-only bind, with no writable alias of its filesystem root."""
    require(str(path) == IDENTITY_PATH, "F02_IDENTITY_PATH")
    mounts = []
    for line in Path("/proc/self/mountinfo").read_text(encoding="utf-8").splitlines():
        parts = line.split()
        require(len(parts) >= 10, "F02_IDENTITY_MOUNT")
        mounts.append((parts[2], parts[3], parts[4], parts[5].split(",")))
    selected = [m for m in mounts if m[2] == "/run/factor02-identity"]
    require(len(selected) == 1 and "ro" in selected[0][3], "F02_IDENTITY_MOUNT")
    device, root, _, _ = selected[0]
    require(not any(dev == device and "rw" in options
                    and (root == other or root.startswith(other.rstrip("/") + "/")
                         or other.startswith(root.rstrip("/") + "/"))
                    for dev, other, _, options in mounts), "F02_IDENTITY_WRITABLE_ALIAS")


def verify_checkout(expected, root):
    """Full checkout checks share a finite pre-connection startup budget."""
    import time

    value = expected.values()
    deadline = time.monotonic()+30
    if "hard_deadline_epoch" in value:
        remaining = value["hard_deadline_epoch"]-time.time()-330
        require(finite(remaining) and remaining > 0, "F02_CHECKOUT_BUDGET")
        deadline = min(deadline, time.monotonic()+remaining)

    def git(*args):
        remaining = deadline-time.monotonic()
        require(remaining > 0, "F02_CHECKOUT_TIMEOUT")
        try:
            result = subprocess.run(["git", "-c", "safe.directory="+str(root),
                                     "-c", "core.autocrlf=true", *args],
                                    cwd=root, capture_output=True,
                                    timeout=remaining, check=False)
        except subprocess.TimeoutExpired:
            raise ValueError("F02_CHECKOUT_TIMEOUT") from None
        except (OSError, subprocess.SubprocessError):
            raise ValueError("F02_CHECKOUT_IDENTITY") from None
        require(result.returncode == 0, "F02_CHECKOUT_IDENTITY")
        require(time.monotonic() < deadline, "F02_CHECKOUT_TIMEOUT")
        return result.stdout.decode("utf-8").strip()

    require(git("rev-parse", "HEAD") == value["harness_sha"], "F02_HARNESS_MISMATCH")
    is_compare = value.get("execution_mode") in COMPARE_MODES
    is_f08 = value.get("execution_mode") == "factor08-compare"
    if "execution_mode" in value:
        snapshot = checkout_snapshot(
            root,
            deadline=deadline,
            allow_factor03_business=is_compare,
            allow_factor08_business=is_f08,
        )
        require(snapshot["fingerprint"] == value["source_fingerprint"]
                and (value["execution_mode"] == "smoke" or not snapshot["dirty"]),
                "F02_CHECKOUT_IDENTITY")
    else:
        require(not git("status", "--porcelain", "--untracked-files=all"), "F02_DIRTY_CHECKOUT")
    if is_f08:
        changed = [p for p in git("diff", "--name-only", BUSINESS_SHA, "--",
                                  "backend", "config", "migrations").splitlines() if p]
        require(set(changed) <= FACTOR08_ALLOWED_BUSINESS_PATHS, "F02_BUSINESS_SOURCE")
    elif is_compare:
        changed = [p for p in git("diff", "--name-only", BUSINESS_SHA, "--",
                                  "backend", "config", "migrations").splitlines() if p]
        require(set(changed) <= FACTOR03_ALLOWED_BUSINESS_PATHS, "F02_BUSINESS_SOURCE")
    else:
        require(not git("diff", BUSINESS_SHA, "--", "backend", "config", "migrations"),
                "F02_BUSINESS_SOURCE")
    require(not (Path(root)/".env").exists(), "F02_ENV_FILE_FORBIDDEN")


def checkout_snapshot(
    root, *, deadline=None, allow_factor03_business=False, allow_factor08_business=False,
):
    """Record development bytes and both diffs; never export diff text or secrets.

    LF and CRLF have the same source identity. Symlinks/junctions, ignored secret
    files and frozen business modifications are never development exemptions.
    """
    import time

    root = Path(root).absolute()
    deadline = min(deadline if deadline is not None else float("inf"), time.monotonic() + 30)

    def git(*args):
        remaining = deadline - time.monotonic()
        require(remaining > 0, "F02_CHECKOUT_TIMEOUT")
        try:
            result = subprocess.run(
                ["git", "-c", "safe.directory=" + str(root), "-c", "core.autocrlf=true", *args],
                cwd=root,
                capture_output=True,
                timeout=remaining,
                check=False,
            )
        except subprocess.TimeoutExpired:
            raise ValueError("F02_CHECKOUT_TIMEOUT") from None
        except (OSError, subprocess.SubprocessError):
            raise ValueError("F02_CHECKOUT_IDENTITY") from None
        require(result.returncode == 0, "F02_CHECKOUT_IDENTITY")
        require(time.monotonic() < deadline, "F02_CHECKOUT_TIMEOUT")
        return result.stdout

    require(not (root / ".env").exists(), "F02_ENV_FILE_FORBIDDEN")
    changed = [
        p for p in git("diff", "--name-only", BUSINESS_SHA, "--",
                       "backend", "config", "migrations").decode().splitlines() if p
    ]
    if allow_factor08_business:
        require(set(changed) <= FACTOR08_ALLOWED_BUSINESS_PATHS, "F02_BUSINESS_SOURCE")
    elif allow_factor03_business:
        require(set(changed) <= FACTOR03_ALLOWED_BUSINESS_PATHS, "F02_BUSINESS_SOURCE")
    else:
        require(not changed, "F02_BUSINESS_SOURCE")
    files = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    unique_names = sorted(set(files.decode("utf-8").rstrip("\0").split("\0")))
    checked_dirs = set()
    for name in unique_names:
        path = root / name
        require(
            name and path.is_relative_to(root) and ".." not in Path(name).parts, "F02_IDENTITY_PATH"
        )
        for parent in path.parents:
            if parent in checked_dirs:
                break
            info = parent.lstat()
            require(
                not stat.S_ISLNK(info.st_mode)
                and not getattr(info, "st_file_attributes", 0) & 0x400,
                "F02_IDENTITY_LINK",
            )
            checked_dirs.add(parent)
        require(time.monotonic() < deadline, "F02_CHECKOUT_TIMEOUT")

    stop = threading.Event()

    def hash_file(name):
        if stop.is_set():
            return name, ""
        require(time.monotonic() < deadline, "F02_CHECKOUT_TIMEOUT")
        path = root / name
        info = path.lstat()
        require(
            not stat.S_ISLNK(info.st_mode)
            and not getattr(info, "st_file_attributes", 0) & 0x400,
            "F02_IDENTITY_LINK",
        )
        raw = path.read_bytes()
        digest_hex = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
        require(time.monotonic() < deadline, "F02_CHECKOUT_TIMEOUT")
        return name, digest_hex

    sources = {}
    if len(unique_names) <= 1:
        for name in unique_names:
            k, v = hash_file(name)
            sources[k] = v
    else:
        pool = ThreadPoolExecutor(max_workers=min(8, len(unique_names)))
        try:
            for name, digest_hex in pool.map(hash_file, unique_names):
                sources[name] = digest_hex
        except BaseException:
            stop.set()
            pool.shutdown(wait=True, cancel_futures=True)
            raise
        else:
            pool.shutdown(wait=True)
    require(not git("ls-files", "--unmerged"), "F02_CHECKOUT_IDENTITY")
    staged, unstaged = git("diff", "--cached", "--binary"), git("diff", "--binary")
    untracked = [
        p
        for p in git("ls-files", "-z", "--others", "--exclude-standard")
        .decode()
        .rstrip("\0")
        .split("\0")
        if p
    ]
    value = dict(
        head=git("rev-parse", "HEAD").decode().strip(),
        sources=sources,
        staged_diff_sha256=hashlib.sha256(staged).hexdigest(),
        unstaged_diff_sha256=hashlib.sha256(unstaged).hexdigest(),
        untracked=untracked,
        dirty=bool(staged or unstaged or untracked),
    )
    value["fingerprint"] = digest(value)
    return value


def executor_identity(path, run_id, root):
    from scripts.factor02_measurement import startup_phase

    with startup_phase("IDENTITY_MOUNT"):
        verify_identity_mount(path)
    with startup_phase("EXECUTION_IDENTITY"):
        expected = read_identity(path)
        require(expected.values()["run_id"] == run_id)
    with startup_phase("CHECKOUT"):
        verify_checkout(expected, root)
    with startup_phase("ENVIRONMENT"):
        value = expected.values()
        require(os.environ.get("V14_TEST_INSTANCE") == value["marker"]
                and os.environ.get("V14_TEST_SYSTEM_IDENTIFIER") == value["system_identifier"],
                "F02_CONTROL_INSTANCE_IDENTITY")
    with startup_phase("CREDENTIAL_VALIDATION"):
        prepare_app_environment(run_id)
    return expected


def app_environment(config):
    from scripts.factor02_measurement import FLAGS

    env = dict(PYTHONPATH="/workspace/backend:/workspace", PYTHONDONTWRITEBYTECODE="1",
        GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="safe.directory", GIT_CONFIG_VALUE_0="/workspace",
        V14_TEST_INSTANCE=config["marker"], V14_TEST_SYSTEM_IDENTIFIER=config["system_identifier"],
        FACTOR02_CREDENTIAL_FILE="/run/secrets/pg-password", LLM_ENABLED="false",
        **{key.upper(): "false" for key in FLAGS})
    if config.get("execution_mode") == "factor03-compare":
        opt_mode = config.get("optimization_mode")
        require(opt_mode in {"OFF", "ON"}, "F02_EXECUTION_CONFIG")
        env["SOURCE_VERIFY_OPTIMIZATION_ENABLED"] = "true" if opt_mode == "ON" else "false"
    elif config.get("execution_mode") == "factor04-compare":
        opt_mode = config.get("optimization_mode")
        require(opt_mode in {"OFF", "ON"}, "F02_EXECUTION_CONFIG")
        env["SOURCE_VERIFY_OPTIMIZATION_ENABLED"] = "true"
        env["FACTOR_CPU_OPTIMIZATION_ENABLED"] = "true" if opt_mode == "ON" else "false"
    elif config.get("execution_mode") == "factor05-compare":
        opt_mode = config.get("optimization_mode")
        require(opt_mode in {"OFF", "ON"}, "F02_EXECUTION_CONFIG")
        env["SOURCE_VERIFY_OPTIMIZATION_ENABLED"] = "true"
        env["FACTOR_CPU_OPTIMIZATION_ENABLED"] = "true"
        env["FACTOR_INPUT_REUSE_ENABLED"] = "true" if opt_mode == "ON" else "false"
    elif config.get("execution_mode") == "factor06-compare":
        opt_mode = config.get("optimization_mode")
        require(opt_mode in {"OFF", "ON"}, "F02_EXECUTION_CONFIG")
        env["SOURCE_VERIFY_OPTIMIZATION_ENABLED"] = "true"
        env["FACTOR_CPU_OPTIMIZATION_ENABLED"] = "true"
        env["FACTOR_INPUT_REUSE_ENABLED"] = "false"
        env["PUBLICATION_CANDIDATE_LOOKUP_OPTIMIZATION_ENABLED"] = (
            "true" if opt_mode == "ON" else "false"
        )
    elif config.get("execution_mode") == "factor08-compare":
        opt_mode = config.get("optimization_mode")
        require(opt_mode in {"OFF", "ON"}, "F02_EXECUTION_CONFIG")
        env["SOURCE_VERIFY_OPTIMIZATION_ENABLED"] = "true"
        env["FACTOR_CPU_OPTIMIZATION_ENABLED"] = "true"
        env["FACTOR_INPUT_REUSE_ENABLED"] = "false"
        env["PUBLICATION_CANDIDATE_LOOKUP_OPTIMIZATION_ENABLED"] = "false"
        env["RECALCULATION_LATENCY_OPTIMIZATION_ENABLED"] = (
            "true" if opt_mode == "ON" else "false"
        )
    return env


def prepare_app_environment(run_id):
    """Credential only enters this isolated process's memory, before DB imports."""
    from urllib.parse import quote

    path = Path("/run/secrets/pg-password")
    require(os.environ.get("FACTOR02_CREDENTIAL_FILE") == str(path), "F02_CREDENTIAL_FILE")
    raw = path.read_text(encoding="utf-8")
    require(re.fullmatch(r"[0-9a-f]{64}", raw), "F02_CREDENTIAL_FILE")
    require(os.access("/evidence", os.W_OK), "F02_EVIDENCE_PERMISSIONS")
    require(os.geteuid() == os.getegid() == 10001, "F02_APP_USER")
    require(str(UUID(run_id)) == run_id, "F02_RUN_ID")
    from scripts.factor02_measurement import write_new

    proof = dict(run_id=run_id, uid=10001, gid=10001, writable=True)
    output = Path("/evidence")/("uid-"+run_id+".json")
    write_new(output, proof)
    require(json.loads(output.read_text(encoding="utf-8")) == proof, "F02_EVIDENCE_PERMISSIONS")
    os.environ["TEST_DATABASE_URL"] = ("postgresql+psycopg://factor02_owner:" + quote(raw)
        + "@127.0.0.1/factor02_control_test")


def mount_source(value):
    """Only documented Docker Desktop drive aliases, never arbitrary translations."""
    require(type(value) is str and not any(c in value for c in ("\x00", "\n", "\r", ",")),
            "F02_MOUNT_SOURCE")
    value = value.replace("\\", "/")
    require(not value.startswith("//") and ".." not in value.split("/"), "F02_MOUNT_SOURCE")
    for prefix in ("/run/desktop/mnt/host/", "/host_mnt/"):
        if value.startswith(prefix):
            tail = value[len(prefix):]
            require(re.match(r"^[a-zA-Z]/", tail), "F02_MOUNT_SOURCE")
            value = tail[0] + ":/" + tail[2:]
    if re.match(r"^[a-zA-Z]:/", value):
        return ntpath.normpath(value).replace("\\", "/").casefold().rstrip("/")
    require(value.startswith("/"), "F02_MOUNT_SOURCE")
    return str(Path(value)).rstrip("/")


def pg_command(config):
    require(str(UUID(config["marker"])) == config["marker"])
    return ["postgres", "-c", "shared_buffers=512MB", "-c", "work_mem=4MB", "-c",
            "max_connections=20", "-c", "autovacuum=on", "-c", "listen_addresses=127.0.0.1",
            "-c", "v14.test_instance="+config["marker"]]


def pg_environment():
    return dict(POSTGRES_USER="factor02_owner", POSTGRES_DB="factor02_control_test",
                POSTGRES_PASSWORD_FILE="/run/secrets/pg-password")


def verify_environment(actual, required):
    pairs = [value.split("=", 1) for value in actual or []]
    require(all(len(p) == 2 for p in pairs) and len({p[0] for p in pairs}) == len(pairs),
            "F02_ENVIRONMENT")
    values = dict(pairs)
    allowed = set(required) | {"PATH", "LANG", "GPG_KEY", "PYTHON_VERSION", "PYTHON_SHA256",
                               "PYTHON_PIP_VERSION", "PYTHON_SETUPTOOLS_VERSION", "PG_MAJOR",
                               "PG_VERSION", "PG_SHA256", "PGDATA", "GOSU_VERSION"}
    require(set(values) <= allowed and all(values.get(k) == v for k, v in required.items()),
            "F02_ENVIRONMENT")
    require("PGDATA" not in values or values["PGDATA"] == "/var/lib/postgresql/data",
            "F02_ENVIRONMENT")


def verify_pg_runtime(config, pg):
    require(pg["Id"] == config["pg_id"] and pg["Image"] == CANDIDATE_POLICY["PG"]
            and pg.get("Platform") == "linux", "F02_IMAGE_IDENTITY")
    require(pg["Config"].get("Entrypoint") == ["docker-entrypoint.sh"]
            and pg["Config"].get("Cmd") == pg_command(config)
            and pg["Config"].get("User") in (None, "", "postgres"), "F02_PG_COMMAND")
    verify_environment(pg["Config"].get("Env"), pg_environment())
    mounts = pg.get("Mounts", [])
    require(len(mounts) == 2 and any(m.get("Name") == config["pg_volume"]
        and m.get("Type") == "volume" and m.get("Destination") == "/var/lib/postgresql/data"
        for m in mounts) and any(m.get("Destination") == "/run/secrets"
        and m.get("Type") == "bind" and m.get("RW") is False
        and mount_source(m.get("Source")) == mount_source(config["secret_host_dir"])
        for m in mounts), "F02_PG_MOUNT")


def verify_runtime(config, app, pg, expected):
    """Supervisor's independent actual-container check before full collect/lease."""
    require(identity_from_config(config) == expected, "F02_EXECUTION_CONFIG")
    verify_pg_runtime(config, pg)
    for role, value in (("APP", app), ("PG", pg)):
        key = role.lower()
        require(value["Id"] == config[key+"_id"]
                and value["Image"] == CANDIDATE_POLICY[role], "F02_IMAGE_IDENTITY")
        require(value.get("Platform") == "linux", "F02_IMAGE_PLATFORM")
    require(app["Config"].get("User") == "10001:10001", "F02_APP_USER")
    require(app["Config"].get("Cmd") == command(config), "F02_APP_COMMAND")
    require(app["Config"].get("WorkingDir") == "/workspace"
            and app["Config"].get("Entrypoint") in (None, []), "F02_APP_ENTRYPOINT")
    require(pg["Config"].get("Entrypoint") == ["docker-entrypoint.sh"], "F02_PG_ENTRYPOINT")
    require(pg["Config"].get("Cmd") == pg_command(config), "F02_PG_COMMAND")
    verify_environment(app["Config"].get("Env"), app_environment(config))
    tmpfs = app["HostConfig"].get("Tmpfs", {})
    require(set(tmpfs) == {"/tmp"}, "F02_APP_TMPFS")
    options = set(tmpfs["/tmp"].split(","))
    require({"noexec", "nosuid", "uid=10001", "gid=10001", "mode=700"} <= options
            and bool(options & {"size=64m", "size=67108864"}), "F02_APP_TMPFS")
    verify_environment(pg["Config"].get("Env"), pg_environment())
    mounts = app.get("Mounts", [])
    required = {"/workspace": (config["source_host_dir"], False),
                "/run/factor02-identity": (config["identity_host_dir"], False),
                "/evidence": (config["evidence_host_dir"], True),
                "/run/secrets": (config["secret_host_dir"], False)}
    for destination, (source, writable) in required.items():
        matches = [m for m in mounts if m.get("Destination") == destination]
        require(len(matches) == 1 and matches[0].get("Type") == "bind"
                and mount_source(matches[0].get("Source")) == mount_source(source)
                and matches[0].get("RW") is writable,
                "F02_IDENTITY_MOUNT")
    identity_root = mount_source(config["identity_host_dir"])
    for mount in mounts:
        if mount.get("RW"):
            source = mount_source(mount["Source"])
            for protected in (identity_root, mount_source(config["secret_host_dir"]),
                              mount_source(config["source_host_dir"])):
                require(source != protected and not source.startswith(protected+"/")
                        and not protected.startswith(source+"/"), "F02_IDENTITY_WRITABLE_ALIAS")
    pg_mounts = pg.get("Mounts", [])
    require(len(pg_mounts) == 2 and any(m.get("Name") == config["pg_volume"]
        and m.get("Type") == "volume" and m.get("Destination") == "/var/lib/postgresql/data"
        for m in pg_mounts) and any(m.get("Destination") == "/run/secrets"
        and m.get("Type") == "bind" and m.get("RW") is False
        and mount_source(m.get("Source")) == mount_source(config["secret_host_dir"])
        for m in pg_mounts), "F02_PG_MOUNT")


def app_create_arguments(config):
    """Pure launcher adapter. Approval must precede resource creation.

    Identity directory exists before create; identity.json is written after the
    created App's full ID is observed and before start. Never derive it from lease.
    Caller still owns explicit authorization, fresh preflight, PG creation and
    the unchanged finite wave/exit protocol. This function performs no operation.
    """
    require_policy()
    require(config["app_image"] == CANDIDATE_POLICY["APP"]
            and config["pg_image"] == CANDIDATE_POLICY["PG"], "F02_IMAGE_IDENTITY")
    for key in ("source_host_dir", "identity_host_dir", "evidence_host_dir", "secret_host_dir"):
        require(type(config[key]) is str and Path(config[key]).is_absolute()
                and not any(c in config[key] for c in (",", "\n", "\r", "\x00")),
                "F02_IDENTITY_PATH")
    checkout = {"harness_sha": config["harness_sha"]}
    if "execution_mode" in config:
        checkout.update(execution_mode=config["execution_mode"],
                        source_fingerprint=config["source_fingerprint"])
    verify_checkout(TrustedIdentity(tuple(sorted(checkout.items()))), config["source_host_dir"])
    env = [v for k, value in app_environment(config).items() for v in ("--env", k+"="+value)]
    return ["create", "--platform", "linux/amd64", "--user", "10001:10001",
            "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
            "--cgroupns", "private", "--cpus", "2",
            "--memory", "4g", "--memory-swap", "4g", "--restart", "no",
            "--network", "container:" + config["pg_id"], "--workdir", "/workspace",
            "--label", "space.factor02.wave=" + config["wave_id"],
            "--label", "space.factor02.run=" + config["run_id"],
            "--mount", "type=bind,src=" + config["source_host_dir"] + ",dst=/workspace,readonly",
            "--mount", "type=bind,src=" + config["identity_host_dir"]
            + ",dst=/run/factor02-identity,readonly",
            "--mount", "type=bind,src=" + config["evidence_host_dir"] + ",dst=/evidence",
            "--mount", "type=bind,src=" + config["secret_host_dir"] + ",dst=/run/secrets,readonly",
            "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m,uid=10001,gid=10001,mode=700",
            *env, "--entrypoint", "", config["app_image"], *command(config)]


def finalize_created_identity(config, created_app):
    """Host adapter: accepts only an unstarted exact-ID App; returns bytes to seal.

    The external launcher must exclusively create/read back identity.json in its
    pre-bound directory (0444, App cannot write), then re-inspect before start.
    This pure function cannot create/start a container or sign a lease.
    """
    require(created_app["State"]["Status"] == "created"
            and created_app["State"]["Running"] is False, "F02_APP_ALREADY_STARTED")
    require(created_app["Id"] == config["app_id"], "F02_EXECUTION_IDENTITY")
    identity = identity_from_config(config)
    require(created_app["Image"] == identity.values()["app_image"], "F02_IMAGE_IDENTITY")
    return json.dumps(identity.values(), sort_keys=True, allow_nan=False).encode("utf-8")


def seal_created_identity(config, created_app, pg):
    """Explicit host-only post-create/pre-start step; never called by the App.

    Exclusive, flushed, read-back identity, not a lease. Parent directory must be
    prepared by the authorized launcher and bound RO at create. Existing files
    (including torn writes) reserve the identity; this function never retries.
    """
    raw = finalize_created_identity(config, created_app)
    expected = identity_from_config(config)
    verify_runtime(config, created_app, pg, expected)
    path = Path(config["identity_host_dir"])/"identity.json"
    for parent in (path.parent, *path.parent.parents):
        info = parent.lstat()
        require(stat.S_ISDIR(info.st_mode) and not stat.S_ISLNK(info.st_mode)
                and not getattr(info, "st_file_attributes", 0) & 0x400, "F02_IDENTITY_LINK")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL
                         | getattr(os, "O_NOFOLLOW", 0), 0o444)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    require(read_identity(path) == expected, "F02_IDENTITY_READBACK")
    return expected
