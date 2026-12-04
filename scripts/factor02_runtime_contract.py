"""FACTOR-02 v2 launch/identity contract. Candidate policy is NOT approved.

No Docker operations, leases, databases or business imports occur in this module.
The host prepares identity after create and before start; the App only reads it.
Trust covers configuration mistakes, not a malicious host administrator.
"""

import hashlib
import json
import math
import os
import re
import stat
import subprocess
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

BUSINESS_SHA = "4f78d02035c55c33bba5f46cbf16a154c1b2ff87"
IDENTITY_PATH = "/run/factor02-identity/identity.json"
CANDIDATE_POLICY = {
    "schema": "factor02.image-policy.v2",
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
}
# Only a reviewed source change can approve a policy. No CLI/env/config override.
APPROVED_POLICY_SHA256 = None
CONFIG_FIELDS = ("wave_id", "run_id", "harness_sha", "app_id", "pg_id",
                 "app_image", "pg_image", "scale", "output_name", "marker",
                 "system_identifier", "identity_host_dir", "source_host_dir",
                 "evidence_host_dir", "pg_volume", "hard_deadline_epoch")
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
    require(APPROVED_POLICY_SHA256 == policy_identity(), "F02_IMAGE_POLICY_HOLD")
    return policy_identity()


def configuration_identity(config):
    return digest({key: config[key] for key in CONFIG_FIELDS})


def command(config):
    stocks, months = {"Smoke": (10, 1), "Small": (50, 1), "Medium": (150, 3)}[config["scale"]]
    output = config["output_name"]
    require(re.fullmatch(r"[A-Za-z0-9_-]+\.json", output), "F02_OUTPUT_PATH")
    return ["python", "-m", "scripts.business_recalc_measure", "--factor-02", "--arm",
            "baseline", "--stocks", str(stocks), "--months", str(months),
            "--implementation-sha", BUSINESS_SHA, "--run-id", config["run_id"],
            "--supervisor-lease", "/evidence/lease.json", "--execution-identity", IDENTITY_PATH,
            "--output", "/evidence/" + output]


def finite(value):
    return type(value) in (float, int) and math.isfinite(value)


@dataclass(frozen=True)
class TrustedIdentity:
    """Immutable scalar snapshot: never replaced by a renewed lease."""

    fields: tuple

    def values(self):
        return dict(self.fields)


def validate_identity(value):
    require(type(value) is dict and set(value) == set(BINDINGS))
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
    value = {key: config[key] for key in BINDINGS if key in config}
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
    """Before any DB/business import: actual HEAD, clean source and frozen business."""
    value = expected.values()
    def git(*args):
        try:
            result = subprocess.run(["git", *args], cwd=root, capture_output=True,
                                    timeout=5, check=False)
        except (OSError, subprocess.SubprocessError):
            raise ValueError("F02_CHECKOUT_IDENTITY") from None
        require(result.returncode == 0, "F02_CHECKOUT_IDENTITY")
        return result.stdout.decode("utf-8").strip()

    require(git("rev-parse", "HEAD") == value["harness_sha"], "F02_HARNESS_MISMATCH")
    require(not git("status", "--porcelain", "--untracked-files=all"), "F02_DIRTY_CHECKOUT")
    require(not git("diff", BUSINESS_SHA, "--", "backend", "config", "migrations"),
            "F02_BUSINESS_SOURCE")
    require(not (Path(root)/".env").exists(), "F02_ENV_FILE_FORBIDDEN")


def executor_identity(path, run_id, root):
    verify_identity_mount(path)
    expected = read_identity(path)
    require(expected.values()["run_id"] == run_id)
    verify_checkout(expected, root)
    value = expected.values()
    require(os.environ.get("V14_TEST_INSTANCE") == value["marker"]
            and os.environ.get("V14_TEST_SYSTEM_IDENTIFIER") == value["system_identifier"],
            "F02_CONTROL_INSTANCE_IDENTITY")
    return expected


def verify_runtime(config, app, pg, expected):
    """Supervisor's independent actual-container check before full collect/lease."""
    require(identity_from_config(config) == expected, "F02_EXECUTION_CONFIG")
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
    mounts = app.get("Mounts", [])
    required = {"/workspace": (config["source_host_dir"], False),
                "/run/factor02-identity": (config["identity_host_dir"], False),
                "/evidence": (config["evidence_host_dir"], True)}
    for destination, (source, writable) in required.items():
        matches = [m for m in mounts if m.get("Destination") == destination]
        require(len(matches) == 1 and matches[0].get("Type") == "bind"
                and matches[0].get("Source") == source and matches[0].get("RW") is writable,
                "F02_IDENTITY_MOUNT")
    identity_root = Path(config["identity_host_dir"]).resolve()
    for mount in mounts:
        if mount.get("RW"):
            source = Path(mount["Source"]).resolve()
            require(source != identity_root and source not in identity_root.parents
                    and identity_root not in source.parents, "F02_IDENTITY_WRITABLE_ALIAS")
    require(len(pg.get("Mounts", [])) == 1
            and pg["Mounts"][0].get("Name") == config["pg_volume"], "F02_PG_MOUNT")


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
    for key in ("source_host_dir", "identity_host_dir", "evidence_host_dir"):
        require(type(config[key]) is str and Path(config[key]).is_absolute()
                and not any(c in config[key] for c in (",", "\n", "\r", "\x00")),
                "F02_IDENTITY_PATH")
    verify_checkout(TrustedIdentity((("harness_sha", config["harness_sha"]),)),
                    config["source_host_dir"])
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
            "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m,uid=10001,gid=10001,mode=700",
            "--entrypoint", "", config["app_image"], *command(config)]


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
