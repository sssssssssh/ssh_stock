"""FACTOR-02 shared technical executor. Import is inert.

Current execution plans need no owner credential. The legacy scope reader remains
only for historical contracts; factor02_runner never creates or reads approvals.
"""

import json
import math
import os
import re
import secrets
import stat
import subprocess
import time
from pathlib import Path
from uuid import UUID, uuid4

from scripts import factor02_runtime_contract as runtime
from scripts import factor02_supervisor as supervisor
from scripts.factor02_measurement import GIB, require, write_new

# A reviewed source activation binds one specific new Wave, independently of
# ordinary CLI/config fields. None is not permission. No environment override.
APPROVED_WAVE_ID = None  # All consumed Waves remain closed.
# Independently deployed, read-only owner approval. Never supplied by CLI/env.
# Deploy after the activated Harness has its final SHA; no self-SHA cycle.
REPO_ROOT = Path(__file__).absolute().parents[1]
APPROVAL_ROOT = REPO_ROOT.parent / (REPO_ROOT.name+".codex_tmp") / "factor02_approvals"
APPROVED_SCOPE_PATH = None
SCALES = ("Smoke",)*3 + ("Small",)*3 + ("Medium",)*3
FACTOR03_ARMS = (
    ("Small", "OFF"), ("Small", "ON"),
    ("Small", "ON"), ("Small", "OFF"),
    ("Small", "OFF"), ("Small", "ON"),
    ("Medium", "ON"), ("Medium", "OFF"),
    ("Medium", "OFF"), ("Medium", "ON"),
    ("Medium", "ON"), ("Medium", "OFF"),
)
CONSUMED_WAVES = frozenset({"f129cd9d-a474-42b8-9f35-1e25a6052583",
    "d12a4e4f-974b-4ba8-8eb1-abb64bc1f743", "16e42bfe-b412-4e0b-b6fc-501fefcb8606"})


def validate_plan(record):
    """Technical limits, not proof of owner intent. No I/O or authorization file."""
    runtime.require_policy()
    require(record.get("schema") == "factor02.execution-plan.v1", "F02_EXECUTION_IDENTITY")
    mode, wave = record.get("execution_mode"), record.get("wave_id")
    require(mode in {"smoke", "baseline"} | runtime.COMPARE_MODES, "F02_SCALE")
    require(
        type(wave) is str and str(UUID(wave)) == wave and wave not in CONSUMED_WAVES,
        "F02_WAVE_BLOCKED",
    )
    is_compare = mode in runtime.COMPARE_MODES
    expected_business = record.get("harness_sha") if is_compare else (
        runtime.BUSINESS_SHA
    )
    require(
        record.get("business_sha") == expected_business
        and record.get("policy_sha256") == runtime.policy_identity()
        and re.fullmatch(r"[0-9a-f]{40}", record.get("harness_sha", "")),
        "F02_CHECKOUT_IDENTITY",
    )
    limit = 7200 if mode == "smoke" else 28800
    expected_apps = 1 if mode == "smoke" else (12 if is_compare else 9)
    require(
        record.get("budget_seconds") == limit
        and record.get("resources")
        == dict(
            pg=1,
            volumes=1,
            serial_apps=expected_apps,
            concurrent_containers=2,
            new_networks=0,
            new_images=0,
        ),
        "F02_AUTHORIZATION_SCOPE",
    )
    require(
        runtime.finite(record.get("expires_epoch"))
        and 330 < record["expires_epoch"] - time.time() <= limit,
        "F02_HARD_DEADLINE",
    )
    snapshot = record.get("checkout", {})
    require(
        snapshot.get("head") == record["harness_sha"]
        and snapshot.get("fingerprint")
        == runtime.digest({k: v for k, v in snapshot.items() if k != "fingerprint"})
        and (mode == "smoke" or snapshot.get("dirty") is False),
        "F02_CHECKOUT_IDENTITY",
    )
    paths = {k: Path(record[k]) for k in ("source", "evidence", "fallback", "private", "vhdx")}
    require(
        all(p.is_absolute() and ".." not in p.parts for p in paths.values()),
        "F02_AUTHORIZATION_PATH",
    )
    source = paths["source"]
    temporary = source.parent / (source.name + ".codex_tmp")
    require(
        paths["evidence"] == temporary / wave
        and paths["private"] == temporary / "factor02_private" / wave
        and paths["fallback"].name == wave,
        "F02_APPROVED_PATH_LAYOUT",
    )
    canonical = [runtime.mount_source(str(p)) for p in paths.values()]
    require(
        all(
            a != b and not a.startswith(b + "/") and not b.startswith(a + "/")
            for i, a in enumerate(canonical)
            for b in canonical[i + 1 :]
        ),
        "F02_PATH_ALIAS",
    )


def approved_scope():
    require(APPROVED_SCOPE_PATH is not None, "F02_SCOPE_NOT_AUTHORIZED")
    path = Path(APPROVED_SCOPE_PATH)
    require(not path.stat().st_mode & 0o222, "F02_SCOPE_WRITABLE")
    approval = read_record(path)
    require(not path.stat().st_mode & 0o222, "F02_SCOPE_WRITABLE")
    scope = approval["scope"]
    require(approval.get("schema") == "factor02.approved-scope.v1"
            and approval.get("owner_approved") is True
            and approval.get("scope_sha256") == runtime.digest(scope), "F02_SCOPE_IDENTITY")
    return scope


def scope_paths(record):
    paths = {k: runtime.mount_source(record[k])
             for k in ("evidence", "fallback", "private", "source", "vhdx")}
    source, wave = paths["source"], record["wave_id"]
    require(source.startswith("s:/")
            and paths["evidence"] == source+".codex_tmp/"+wave
            and paths["private"] == source+".codex_tmp/factor02_private/"+wave
            and paths["fallback"] == "d:/ssh_stock_factor02_fallback/"+wave,
            "F02_APPROVED_PATH_LAYOUT")
    return paths


def read_record(path, *, limit=65536):
    path = Path(path)
    require(path.is_absolute(), "F02_AUTHORIZATION_PATH")
    for p in (path, *path.parents):
        info = p.lstat()
        require(not p.is_symlink() and not getattr(info, "st_file_attributes", 0) & 0x400,
                "F02_AUTHORIZATION_LINK")
    before = path.stat()
    require(stat.S_ISREG(before.st_mode) and before.st_size <= limit, "F02_AUTHORIZATION_SIZE")
    with path.open("rb") as stream:
        held = os.fstat(stream.fileno())
        raw = stream.read(limit+1)
        after = os.fstat(stream.fileno())
    def identity(info):
        return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns
    require(len(raw) <= limit and identity(before) == identity(held) == identity(after)
            == identity(path.lstat()), "F02_AUTHORIZATION_REPLACED")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=runtime._pairs)


def authorize(record):
    """Independent approved Wave identity plus approved policy, not a CLI bool."""
    if record.get("schema") == "factor02.execution-plan.v1":
        return validate_plan(record)
    # Historical compatibility only. The current CLI accepts technical plans only.
    require(runtime.APPROVED_POLICY_SHA256 == runtime.policy_identity(),
            "F02_IMAGE_POLICY_HOLD")
    runtime.require_policy()
    require(APPROVED_WAVE_ID is not None and record.get("wave_id") == APPROVED_WAVE_ID,
            "F02_WAVE_NOT_AUTHORIZED")
    scope = approved_scope()
    keys = ("wave_id", "policy_sha256", "business_sha", "harness_sha", "budget_seconds",
            "resources", "scope", "expires_epoch", "vhdx_identity", "physical_disks")
    require(record.get("scope_sha256") == runtime.digest(scope)
            and all(record.get(k) == scope.get(k) for k in keys)
            and all(k in scope for k in keys), "F02_SCOPE_IDENTITY")
    require(scope_paths(record) == scope_paths(scope), "F02_SCOPE_PATH")
    require(str(UUID(record["wave_id"])) == record["wave_id"], "F02_WAVE_ID")
    require(record.get("schema") == "factor02.wave-authorization.v1"
            and record.get("owner_approved") is True
            and record.get("scope") == "FACTOR02_SYNTHETIC_BASELINE_9"
            and record.get("business_sha") == runtime.BUSINESS_SHA
            and record.get("policy_sha256") == runtime.policy_identity()
            and re.fullmatch(r"[0-9a-f]{40}", record.get("harness_sha", "")),
            "F02_AUTHORIZATION_IDENTITY")
    require(record.get("budget_seconds") == 8*3600
            and record.get("resources") == dict(pg=1, volumes=1, serial_apps=9,
                concurrent_containers=2, new_networks=0, new_images=0), "F02_AUTHORIZATION_SCOPE")
    require(runtime.finite(record.get("expires_epoch"))
            and 0 < record["expires_epoch"]-time.time() <= 8*3600, "F02_AUTHORIZATION_EXPIRED")
    for key in ("evidence", "fallback", "private", "source", "vhdx"):
        value = record[key]
        require(Path(value).is_absolute() and ".." not in Path(value).parts,
                "F02_AUTHORIZATION_PATH")
        runtime.mount_source(value)
    require(Path(record["evidence"]).name == record["wave_id"]
            and Path(record["fallback"]).name == record["wave_id"], "F02_WAVE_PATH")
    paths = [runtime.mount_source(record[k]) for k in ("evidence", "fallback", "private", "source")]
    require(all(a != b and not a.startswith(b+"/") and not b.startswith(a+"/")
                for i, a in enumerate(paths) for b in paths[i+1:]), "F02_PATH_ALIAS")


def pg_create_arguments(config):
    runtime.require_policy()
    env = [v for k, value in runtime.pg_environment().items() for v in ("--env", k+"="+value)]
    return ["create", "--platform", "linux/amd64", "--cpus", "2", "--memory", "3g",
        "--memory-swap", "3g", "--network", "none", "--cgroupns", "private", "--restart", "no",
        "--label", "space.factor02.wave="+config["wave_id"], "--mount",
        "type=volume,src="+config["pg_volume"]+",dst=/var/lib/postgresql/data", "--mount",
        "type=bind,src="+config["secret_host_dir"]+",dst=/run/secrets,readonly",
        *env, config["pg_image"], *runtime.pg_command(config)]


def verify_result_equivalence(config, evidence, report):
    """Before any successful DROP: reject same-scale input/output drift."""
    fields = ("dataset_sha256", "raw_snapshot", "raw_daily_rows", "windows", "tables",
              "root_row_counts")
    current = {key: report[key] for key in fields}
    if config.get("execution_mode") in runtime.COMPARE_MODES:
        group_start = 1 if config["arm_index"] <= 6 else 7
    else:
        group_start = ((config["arm_index"]-1)//3)*3+1
    for index in range(group_start, config["arm_index"]):
        prior = read_record(Path(evidence)/f"arm-{index}.json", limit=16*1024**2)
        require({key: prior[key] for key in fields} == current, "F02_OUTPUT_EQUIVALENCE")


def physical_disks(vhdx, evidence, fallback):
    drives = []
    for path in (vhdx, evidence, fallback):
        value = runtime.mount_source(str(path))
        require(re.match(r"^[a-z]:/", value), "F02_PHYSICAL_DISK_PLATFORM")
        drives.append(value[0].upper())
    script = ("@("+",".join("'"+d+"'" for d in drives)+") | ForEach-Object { "
        "$f02part=Get-Partition -DriveLetter $_ -ErrorAction Stop; "
        "$f02disk=$f02part | Get-Disk -ErrorAction Stop; "
        "[pscustomobject]@{drive=$_;identity=$f02disk.UniqueId;number=$f02disk.Number;"
        "offline=$f02disk.IsOffline;readonly=$f02disk.IsReadOnly} } | ConvertTo-Json -Compress")
    remaining = (supervisor.DOCKER_DEADLINE.get() or float("inf"))-time.monotonic()
    require(remaining > 0, "F02_DEADLINE")
    try:
        p = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
                           capture_output=True, timeout=min(5, remaining), check=False)
        require(p.returncode == 0 and len(p.stdout) <= 8192, "F02_PHYSICAL_DISK_IDENTITY")
        values = json.loads(p.stdout.decode("utf-8-sig"))
        require(type(values) is list and len(values) == 3, "F02_PHYSICAL_DISK_IDENTITY")
        require(all(v["drive"] == d and v["identity"] and v["offline"] is False
                    and v["readonly"] is False for v, d in zip(values, drives, strict=True)),
                "F02_PHYSICAL_DISK_IDENTITY")
        identities = [runtime.digest({"id":v["identity"], "number":v["number"]}) for v in values]
        require(identities[2] not in identities[:2], "F02_FALLBACK_VOLUME_NOT_INDEPENDENT")
        return identities
    except (OSError, subprocess.SubprocessError, UnicodeError, KeyError, json.JSONDecodeError):
        raise ValueError("F02_PHYSICAL_DISK_IDENTITY") from None


class Host:
    """Finite real adapters. Only Launcher.run after authorize may call mutations."""

    def __init__(self, record):
        self.record = record
        self.owned = {}

    def begin_invocation(self):
        # Never adopt an earlier call's directories, even on the same Host object.
        self.owned = {}

    def storage_deadline(self):
        limit = supervisor.DOCKER_DEADLINE.get()
        require(time.time() < self.record["expires_epoch"]
                and (limit is None or supervisor.time.monotonic() < limit),
                "F02_OUTPUT_DEADLINE")

    def directory_identity(self, path):
        from scripts.diagnostics.factor_recovery_r6_host_disk_guard import checked_host_path

        path = Path(path)
        checked_host_path(path, directory=True)
        before, after = path.lstat(), path.lstat()
        def fact(info):
            require(stat.S_ISDIR(info.st_mode) and info.st_ino != 0
                    and not getattr(info, "st_file_attributes", 0) & 0x400,
                    "F02_OUTPUT_IDENTITY")
            return runtime.mount_source(str(path)), info.st_dev, info.st_ino
        require(fact(before) == fact(after), "F02_OUTPUT_IDENTITY")
        return fact(after)

    def create_directory(self, key, *, mode=0o700):
        """Only a successful exclusive mkdir followed by identity proof grants ownership."""
        from scripts.diagnostics.factor_recovery_r6_host_disk_guard import checked_host_path

        self.storage_deadline()
        root, *child = key.split("/")
        path = Path(self.record[root]).joinpath(*child)
        if child:
            self.require_owned(root)
        checked_host_path(path.parent, directory=True)
        path.mkdir(mode=mode)  # Unknown results are deliberately never registered.
        identity = self.directory_identity(path)
        self.storage_deadline()
        self.owned[key] = identity
        return path

    def require_owned(self, key):
        self.storage_deadline()
        require(key in self.owned, "F02_OUTPUT_UNOWNED")
        root, *child = key.split("/")
        path = Path(self.record[root]).joinpath(*child)
        require(self.directory_identity(path) == self.owned[key], "F02_OUTPUT_IDENTITY")
        if child:
            self.require_owned(root)
        return path

    def guard_output(self, path):
        path = Path(path)
        # Exact parent identity, not a prefix or a caller-provided ownership claim.
        keys = [key for key, fact in self.owned.items()
                if fact[0] == runtime.mount_source(str(path.parent))]
        require(len(keys) == 1, "F02_OUTPUT_UNOWNED")
        self.require_owned(keys[0])
        if keys[0] == "fallback":
            require(self.storage_disks() == self.record["physical_disks"],
                    "F02_OUTPUT_IDENTITY")
            self.require_owned("fallback")
        require(not path.is_symlink(), "F02_OUTPUT_IDENTITY")
        if path.exists():
            info = path.lstat()
            require(stat.S_ISREG(info.st_mode)
                    and not getattr(info, "st_file_attributes", 0) & 0x400,
                    "F02_OUTPUT_IDENTITY")

    def write_output(self, path, value):
        """Independent channel admission and bounded readback; no raw exception text."""
        stage = "F02_OUTPUT_IDENTITY"
        try:
            self.guard_output(path)
            stage = "F02_OUTPUT_WRITE"
            write_new(path, value)
            stage = "F02_OUTPUT_READBACK"
            require(read_record(path, limit=16*1024**2) == value, stage)
            stage = "F02_OUTPUT_IDENTITY"
            self.guard_output(path)
        except (OSError, ValueError) as exc:
            if not isinstance(exc, OSError):
                if type(exc) is ValueError and len(exc.args) == 1 and isinstance(exc.args[0], str):
                    code = supervisor.OUTPUT_GUARD_ERRORS.get(exc.args[0])
                    if code is None:
                        raise
                    stage = code
                elif not (stage == "F02_OUTPUT_READBACK"
                          and isinstance(exc, (json.JSONDecodeError, UnicodeDecodeError))):
                    raise
            failure = OSError(stage)
            failure.persistence_code = stage
            raise failure from None

    def storage_disks(self):
        r = self.record
        return physical_disks(r["vhdx"], r["evidence"], r["fallback"])

    def identity(self):
        from scripts.factor02_cpd_admission import repository_facts

        r = self.record
        if r.get("schema") == "factor02.execution-plan.v1":
            snapshot = runtime.checkout_snapshot(
                r["source"],
                allow_factor03_business=(r.get("execution_mode") in runtime.COMPARE_MODES),
                allow_factor08_business=(r.get("execution_mode") == "factor08-compare"),
            )
            require(snapshot == r["checkout"] and (r["execution_mode"] == "smoke"
                    or not snapshot["dirty"]), "F02_CHECKOUT_IDENTITY")
        else:
            facts = repository_facts(r["source"])
            require(facts["head"] == facts["origin_master"] == r["harness_sha"]
                    and not facts["dirty_paths"] and facts["pinned_sources_verified"]
                    and facts["business_sources_verified"], "F02_CHECKOUT_IDENTITY")
            runtime.verify_checkout(runtime.TrustedIdentity((("harness_sha", r["harness_sha"]),)),
                                    r["source"])
        for role in ("APP", "PG"):
            value, = json.loads(supervisor.docker("image", "inspect",
                                                 runtime.CANDIDATE_POLICY[role]))
            require(value["Id"] == runtime.CANDIDATE_POLICY[role]
                    and value["Os"] == "linux" and value["Architecture"] == "amd64",
                    "F02_IMAGE_IDENTITY")
        require(not supervisor.docker("ps", "--all", "--no-trunc", "--filter",
            "label=space.factor02.wave="+r["wave_id"], "--format", "{{.ID}}").strip(),
            "F02_WAVE_RESOURCE_EXISTS")

    def prepare(self):
        r = self.record
        self.authorized_storage()
        for key in ("evidence", "fallback", "private"):
            self.create_directory(key)
        # A tiny, exclusive, read-back write proves both admitted output paths.
        for key in ("evidence", "fallback"):
            path = Path(r[key])/"write-proof.json"
            proof = dict(wave_id=r["wave_id"], writable=True)
            self.write_output(path, proof)
        secret_dir = self.create_directory("private/secrets", mode=0o755)
        path = secret_dir/"pg-password"
        self.guard_output(path)
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o444)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(secrets.token_hex(32))
            stream.flush()
            os.fsync(stream.fileno())
        self.guard_output(path)
        return str(secret_dir)

    def authorized_storage(self):
        """Fresh read-only identity check before any output/secret creation."""
        from scripts.diagnostics.factor_recovery_r6_host_disk_guard import checked_host_path

        r = self.record
        authorize(r)
        checked_host_path(r["source"], directory=True)
        checked_host_path(r["vhdx"])
        for key in ("evidence", "fallback", "private"):
            path = Path(r[key])
            checked_host_path(path.parent, directory=True)
            require(not path.exists() and not path.is_symlink(), "F02_WAVE_PATH_EXISTS")
        facts = supervisor.host_preflight(r["vhdx"], Path(r["evidence"]).parent,
                                           Path(r["fallback"]).parent)
        require({k: facts["identity"][k] for k in ("volume", "device", "inode")}
                == r["vhdx_identity"], "F02_VHDX_IDENTITY")
        require(physical_disks(r["vhdx"], r["evidence"], r["fallback"])
                == r["physical_disks"], "F02_PHYSICAL_DISK_IDENTITY")

    def preflight(self):
        r = self.record
        facts = supervisor.host_preflight(r["vhdx"], r["evidence"], r["fallback"])
        facts["physical_disks"] = physical_disks(r["vhdx"], r["evidence"], r["fallback"])
        return facts

    def reserve(self, host):
        r = self.record
        for key in ("evidence", "fallback", "private"):
            self.require_owned(key)
        self.write_output(Path(r["fallback"])/"wave-reserved.json", dict(
            wave_id=r["wave_id"], authorization_sha256=runtime.digest(r)))
        self.require_owned("evidence")
        if r.get("schema") == "factor02.execution-plan.v1":
            host = dict(host, execution_mode=r["execution_mode"],
                        budget_seconds=r["budget_seconds"])
        wave = supervisor.open_wave(r["evidence"], host)
        if r.get("schema") == "factor02.execution-plan.v1":
            self.write_output(Path(r["evidence"])/"execution-plan.json", r)
            wave.update(execution_mode=r["execution_mode"], budget_seconds=r["budget_seconds"])
        return wave

    def persist(self, name, value):
        require(Path(name).name == name, "F02_OUTPUT_IDENTITY")
        return supervisor.persist_result(Path(self.record["evidence"])/name,
                                         self.record["fallback"], value, writer=self.write_output)

    def volume(self, config):
        for key in ("evidence", "fallback", "private"):
            self.require_owned(key)
        require(config["pg_volume"] not in supervisor.docker("volume", "ls", "--format",
                "{{.Name}}").splitlines(), "F02_PG_VOLUME_EXISTS")
        name = supervisor.docker("volume", "create", "--label",
            "space.factor02.wave="+config["wave_id"], config["pg_volume"]).strip()
        require(name == config["pg_volume"], "F02_VOLUME_CREATION_UNCONFIRMED")
        actual, = json.loads(supervisor.docker("volume", "inspect", name))
        require(actual["Name"] == name and actual["Driver"] == "local"
                and not actual.get("Options") and actual["Labels"].get("space.factor02.wave")
                == config["wave_id"], "F02_PG_VOLUME_OWNERSHIP")

    def create(self, config, role):
        for key in ("evidence", "fallback", "private"):
            self.require_owned(key)
        args = pg_create_arguments(config) if role == "PG" else runtime.app_create_arguments(config)
        identity = supervisor.docker(*args).strip()
        require(re.fullmatch(r"[0-9a-f]{64}", identity), "F02_CREATE_UNCONFIRMED")
        return identity

    def inspect(self, config, role):
        value = supervisor.container(config[role.lower()+"_id"], wave_id=config["wave_id"],
            role=role.lower(), image=config[role.lower()+"_image"])
        if role == "PG":
            runtime.verify_pg_runtime(config, value)
        return value

    def start(self, config, role):
        identity = config[role.lower()+"_id"]
        value = self.inspect(config, role)
        require(value["State"]["Status"] == "created" and not value["State"]["Running"],
                "F02_ALREADY_STARTED")
        require(supervisor.docker("start", identity).strip() == identity, "F02_START_UNCONFIRMED")

    def ready(self, config):
        began, outer = time.monotonic(), supervisor.DOCKER_DEADLINE.get()
        require(outer is not None and math.isfinite(outer) and outer-330 > began,
                "F02_PG_READINESS_BUDGET")
        deadline = min(began+60, outer-330)
        token = supervisor.DOCKER_DEADLINE.set(deadline)
        stage_token = supervisor.ADMISSION_STAGE.set("PG_FINAL_READINESS")
        target_token = supervisor.DOCKER_TARGETS.set({"PG": config["pg_id"]})
        def guard():
            now = time.monotonic()
            require(math.isfinite(now) and began <= now < deadline,
                    "F02_PG_READINESS_TIMEOUT")
            require(self.record.get("expires_epoch", float("inf")) > time.time(),
                    "F02_DEADLINE")
            require(not any((Path(self.record[k])/"cancel.request").exists()
                            for k in ("evidence", "fallback") if k in self.record),
                    "F02_USER_CANCEL")
        def inspected():
            guard()
            value = self.inspect(config, "PG")
            require(value["State"]["Running"] and value["State"]["Pid"] > 0
                    and value["RestartCount"] == 0, "F02_PG_STATE")
            return value["State"]["Pid"], value["State"]["StartedAt"]
        try:
            identity = inspected()
            # Only WAIT permits another observation, within one unchanging deadline.
            # Docker failures and unknown probe results are never retried.
            for _ in range(301):
                require(inspected() == identity, "F02_PG_STATE")
                state = supervisor.docker("exec", "--user", "postgres", config["pg_id"],
                    "sh", "-c", supervisor.PG_READINESS_PROBE).strip()
                guard()
                require(state in {"WAIT", "READY"}, "F02_PG_READINESS_PROTOCOL")
                if state == "READY":
                    break
                remaining = deadline-time.monotonic()
                require(remaining > 0, "F02_PG_READINESS_TIMEOUT")
                time.sleep(min(0.2, remaining))
            else:
                raise ValueError("F02_PG_READINESS_TIMEOUT")
            require(inspected() == identity, "F02_PG_STATE")
            observer = supervisor.LiveObservation(dict(config, run_id=str(uuid4()),
                output_name="ready.json"), self.record["evidence"], self.record.get("fallback"))
            supervisor.ADMISSION_STAGE.set("PG_IDENTITY_QUERY")
            guard()
            value = json.loads(observer.query("SELECT json_build_object('version',"
                "current_setting('server_version_num')::int/10000,'marker',"
                "current_setting('v14.test_instance',true),'system_identifier',"
                "(SELECT system_identifier::text FROM pg_control_system()),"
                "'shared_buffers',pg_size_bytes(current_setting('shared_buffers')),"
                "'work_mem',pg_size_bytes(current_setting('work_mem')),"
                "'max_connections',current_setting('max_connections')::int,"
                "'autovacuum',current_setting('autovacuum'))", "factor02_control_test"))
            guard()
            supervisor.ADMISSION_STAGE.set("PG_CONFIGURATION")
            require(value.get("version") == 17 and value.get("marker") == config["marker"]
                    and re.fullmatch(r"[1-9][0-9]*", value.get("system_identifier", ""))
                    and value.get("shared_buffers") == GIB//2 and value.get("work_mem") == 4*1024**2
                    and value.get("max_connections") == 20 and value.get("autovacuum") == "on",
                    "F02_PG_CONFIGURATION")
            supervisor.ADMISSION_STAGE.set("PG_DATABASE_ALLOWLIST")
            databases = observer.query("SELECT datname FROM pg_database", "factor02_control_test")
            guard()
            require(set(databases.splitlines()) == {
                        "template0", "template1", "postgres", "factor02_control_test"},
                    "F02_UNEXPECTED_DATABASES")
            require(inspected() == identity, "F02_PG_STATE")
            return value["system_identifier"]
        except Exception as exc:
            try:
                exc.factor02_failure_stage = supervisor.ADMISSION_STAGE.get()
            except Exception:
                pass  # An invalid attachment cannot replace the original exception.
            raise
        finally:
            supervisor.DOCKER_TARGETS.reset(target_token)
            supervisor.ADMISSION_STAGE.reset(stage_token)
            supervisor.DOCKER_DEADLINE.reset(token)

    def seal(self, config):
        key = f'private/identity-{config["arm_index"]}'
        require(Path(config["identity_host_dir"]) == Path(self.record["private"])/
                f'identity-{config["arm_index"]}', "F02_OUTPUT_IDENTITY")
        self.create_directory(key, mode=0o755)

    def arm_preflight(self, config, wave):
        host = self.preflight()
        require(host["identity"] == wave["identity"]
                and host["physical_disks"] == config["physical_disks"], "F02_VHDX_IDENTITY")
        require(host["host_free"] >= {"Smoke":20, "Small":30, "Medium":40}[config["scale"]]*GIB,
                "F02_HOST_DISK")
        require(all(0 <= host[k]-wave[k] < 8*GIB for k in ("logical", "allocated")),
                "F02_WAVE_DISK_GROWTH")

    def bind(self, config):
        app, pg = self.inspect(config, "APP"), self.inspect(config, "PG")
        self.guard_output(Path(config["identity_host_dir"])/"identity.json")
        runtime.seal_created_identity(config, app, pg)
        self.guard_output(Path(config["identity_host_dir"])/"identity.json")
        expected = runtime.read_identity(Path(config["identity_host_dir"])/"identity.json")
        runtime.verify_runtime(config, self.inspect(config, "APP"), self.inspect(config, "PG"),
                               expected)

    def monitor(self, config):
        r = self.record
        return supervisor.monitor(config, r["evidence"], r["fallback"],
                                   Path(r["evidence"])/f'supervisor-{config["arm_index"]}.json')

    def result(self, config):
        self.require_owned("evidence")
        return read_record(Path(self.record["evidence"])/config["output_name"], limit=16*1024**2)

    def stop(self, config, roles):
        original = supervisor.DOCKER_DEADLINE.get()
        require(original is not None, "F02_EXIT_UNCONFIRMED")
        token = supervisor.DOCKER_DEADLINE.set(min(original, time.monotonic()+330))
        try:
            confirmed = not config.get("unconfirmed_creation")
            for role in roles:
                if not config.get(role.lower()+"_id"):
                    continue
                try:
                    require(time.monotonic() < original, "F02_EXIT_UNCONFIRMED")
                    value = self.inspect(config, role)
                    if value["State"]["Running"]:
                        supervisor.docker("stop", "--timeout", "10", value["Id"], timeout=15)
                    actual = self.inspect(config, role)
                    require(not actual["State"]["Running"] and actual["State"]["Pid"] == 0,
                            "F02_EXIT_UNCONFIRMED")
                except Exception:
                    confirmed = False  # Try the other owned role once; never retry this one.
            require(confirmed, "F02_EXIT_UNCONFIRMED")
            require(time.monotonic() < supervisor.DOCKER_DEADLINE.get(),
                    "F02_EXIT_UNCONFIRMED")
        finally:
            supervisor.DOCKER_DEADLINE.reset(token)


class Launcher:
    def __init__(self, record, host=None, *, clock=time.monotonic, epoch=time.time):
        self.record, self.host = record, host if host is not None else Host(record)
        self.clock, self.epoch = clock, epoch

    def persist(self, name, value):
        # A fallback is useful retained evidence, never primary confirmation.
        limit = supervisor.DOCKER_DEADLINE.get()
        require(limit is None or self.clock() < limit, "F02_RECEIPT_UNCONFIRMED")
        expected = json.loads(json.dumps(value))
        returned = self.host.persist(name, value)
        require(type(returned) is dict and returned == expected,
                "F02_RECEIPT_UNCONFIRMED")
        require(read_record(Path(self.record["evidence"])/name) == expected,
                "F02_RECEIPT_UNCONFIRMED")
        require(limit is None or self.clock() < limit, "F02_RECEIPT_UNCONFIRMED")
        return returned

    def run(self):
        # Include authorization and the first read-only identity operation: a Docker
        # failure there must not append to a caller's previous diagnostic list.
        stage_token = supervisor.ADMISSION_STAGE.set("UNKNOWN")
        targets_token = supervisor.DOCKER_TARGETS.set({})
        failures_token = supervisor.DOCKER_FAILURES.set([])
        try:
            return self._run()
        except Exception as exc:
            try:
                exc.factor02_failure_stage = supervisor.ADMISSION_STAGE.get()
            except Exception:
                pass
            raise
        finally:
            supervisor.DOCKER_FAILURES.reset(failures_token)
            supervisor.DOCKER_TARGETS.reset(targets_token)
            supervisor.ADMISSION_STAGE.reset(stage_token)

    def _run(self):
        r, host = self.record, self.host
        host.begin_invocation()
        authorize(r)  # Before any mutation, including evidence directory creation.
        supervisor.ADMISSION_STAGE.set("CONTAINER_IDENTITY")
        host.identity()
        storage_token = supervisor.OUTPUT_GUARD.set(host.guard_output)
        writer_token = supervisor.RESULT_WRITER.set(host.write_output)
        supervisor.ADMISSION_STAGE.set("HOST_PREPARE")
        config, started, wave, results, comparable = {}, None, None, [], {}
        exit_attempted, exit_confirmed, token = False, False, None
        try:
            secret = host.prepare()
            supervisor.ADMISSION_STAGE.set("HOST_PREFLIGHT")
            initial = host.preflight()
            require({k: initial["identity"][k] for k in ("volume", "device", "inode")}
                    == r["vhdx_identity"] and initial["physical_disks"] == r["physical_disks"],
                    "F02_VHDX_IDENTITY")
            # Original launch floors; ResourceGuard remains the live authority.
            require(initial["host_ram_free"] >= 10*GIB and initial["docker_ram"] >= 9*GIB
                    and initial["docker_cpus"] >= 4 and initial["evidence_free"] >= 8*GIB
                    and initial["fallback_free"] >= GIB, "F02_RESOURCE_DEFERRED")
            ids = initial["identity"]
            require(ids["fallback_volume"] not in (ids["volume"], ids["evidence_volume"]),
                    "F02_FALLBACK_VOLUME_NOT_INDEPENDENT")
            supervisor.ADMISSION_STAGE.set("WAVE_RESERVE")
            wave = host.reserve(initial)
            started = wave["started_monotonic"]
            deadline = min(started+r.get("budget_seconds", 8*3600),
                           started+r["expires_epoch"]-wave["started_epoch"])
            config = dict(wave_id=r["wave_id"], harness_sha=r["harness_sha"],
                app_image=runtime.CANDIDATE_POLICY["APP"], pg_image=runtime.CANDIDATE_POLICY["PG"],
                pg_volume="factor02-"+UUID(r["wave_id"]).hex, marker=r["wave_id"],
                source_host_dir=r["source"], evidence_host_dir=r["evidence"],
                secret_host_dir=secret, vhdx=r["vhdx"], physical_disks=initial["physical_disks"])
            if r.get("schema") == "factor02.execution-plan.v1":
                config.update(execution_mode=r["execution_mode"],
                              source_fingerprint=r["checkout"]["fingerprint"])
                if r["execution_mode"] in runtime.COMPARE_MODES:
                    config["business_sha"] = r["business_sha"]
            token = supervisor.DOCKER_DEADLINE.set(deadline)
            def provision(operation, *args, stage):
                require(stage in supervisor.FAILURE_STAGES, "F02_UNKNOWN_EXCEPTION")
                supervisor.ADMISSION_STAGE.set(stage)
                supervisor.DOCKER_TARGETS.set({role: config.get(role.lower()+"_id")
                                              for role in ("APP", "PG")})
                require(self.clock()+330 < supervisor.DOCKER_DEADLINE.get(), "F02_EXIT_BUDGET")
                require(abs((self.clock()-started)
                            -(self.epoch()-wave["started_epoch"])) <= 5,
                        "F02_WAVE_CLOCK_CHANGED")
                return operation(*args)
            provision(host.volume, config, stage="PG_VOLUME_CREATE")
            config["unconfirmed_creation"] = "PG"
            config["pg_id"] = provision(host.create, config, "PG", stage="PG_CONTAINER_CREATE")
            config.pop("unconfirmed_creation")
            provision(host.start, config, "PG", stage="PG_CONTAINER_START")
            config["system_identifier"] = provision(host.ready, config, stage="PG_FINAL_READINESS")
            if r.get("execution_mode") == "smoke":
                arm_specs = (("Smoke", None),)
            elif r.get("execution_mode") in runtime.COMPARE_MODES:
                arm_specs = FACTOR03_ARMS
            else:
                arm_specs = tuple((s, None) for s in SCALES)
            for index, (scale, opt_mode) in enumerate(arm_specs, 1):
                require(not any((Path(r[k])/"cancel.request").exists()
                                for k in ("evidence", "fallback")), "F02_USER_CANCEL")
                duration = {"Smoke": 1800, "Small": 2700, "Medium": 4500}[scale]
                arm_started = self.clock()
                arm_deadline = arm_started+duration
                require(arm_deadline < deadline, "F02_INSUFFICIENT_REMAINING_BUDGET")
                # Preserve one absolute Wave clock; no pause/restart/replacement.
                require(abs((self.clock()-started)-(self.epoch()-wave["started_epoch"])) <= 5,
                        "F02_WAVE_CLOCK_CHANGED")
                config.update(arm_index=index, scale=scale, run_id=str(uuid4()),
                    output_name=f"arm-{index}.json", lease_name=f"lease-{index}.json",
                    identity_host_dir=str(Path(r["private"])/f"identity-{index}"),
                    arm_started_monotonic=arm_started,
                    arm_deadline_monotonic=arm_deadline,
                    hard_deadline_epoch=wave["started_epoch"]+arm_deadline-started-1)
                if opt_mode is not None:
                    config["optimization_mode"] = opt_mode
                else:
                    config.pop("optimization_mode", None)
                supervisor.DOCKER_DEADLINE.set(arm_deadline)
                config.pop("app_id", None)
                provision(host.arm_preflight, config, wave, stage="FIRST_ARM_PREFLIGHT")
                provision(host.seal, config, stage="APP_IDENTITY_SEAL")
                config["unconfirmed_creation"] = "APP"
                config["app_id"] = provision(host.create, config, "APP",
                                             stage="APP_CONTAINER_CREATE")
                config.pop("unconfirmed_creation")
                require(config["app_id"] != config["pg_id"], "F02_APP_IDENTITY")
                provision(host.bind, config, stage="APP_IDENTITY_SEAL")
                # Both startup and full collect consume the unchanged arm clock.
                provision(host.start, config, "APP", stage="APP_CONTAINER_START")
                result = provision(host.monitor, config, stage="APP_MONITOR")
                require(result.get("status") == "COMPLETE" and result.get("cleanup")
                        == "CONFIRMED_OWNED_DATABASE_ABSENT", "F02_ARM_FAILED_RETAINED")
                report = host.result(config)
                require(report["run_id"] == config["run_id"]
                        and report["factor02"]["status"] == "COMPLETE"
                        and report["factor02"]["commit"] == "CONFIRMED"
                        and report["runs"][0]["job_status"] == "SUCCESS"
                        and report["runs"][0]["publication_state"] == "PUBLISHED",
                        "F02_TERMINAL_NOT_SUCCESS")
                if opt_mode is not None:
                    if r.get("execution_mode") == "factor08-compare":
                        require(
                            report.get("factor08_recalc_latency_mode") == opt_mode
                            and report.get("factor06_candidate_lookup_mode") == "OFF"
                            and report.get("factor05_input_reuse_mode") == "OFF"
                            and report.get("factor04_cpu_opt_mode") == "ON"
                            and report.get("factor03_source_verify_mode") == "ON",
                            "F02_EXECUTION_CONFIG",
                        )
                    elif r.get("execution_mode") == "factor06-compare":
                        require(
                            report.get("factor06_candidate_lookup_mode") == opt_mode
                            and report.get("factor05_input_reuse_mode") == "OFF"
                            and report.get("factor04_cpu_opt_mode") == "ON"
                            and report.get("factor03_source_verify_mode") == "ON",
                            "F02_EXECUTION_CONFIG",
                        )
                    elif r.get("execution_mode") == "factor05-compare":
                        require(
                            report.get("factor05_input_reuse_mode") == opt_mode
                            and report.get("factor04_cpu_opt_mode") == "ON"
                            and report.get("factor03_source_verify_mode") == "ON",
                            "F02_EXECUTION_CONFIG",
                        )
                    elif r.get("execution_mode") == "factor04-compare":
                        require(
                            report.get("factor04_cpu_opt_mode") == opt_mode
                            and report.get("factor03_source_verify_mode") == "ON",
                            "F02_EXECUTION_CONFIG",
                        )
                    else:
                        require(report.get("factor03_source_verify_mode") == opt_mode,
                                "F02_EXECUTION_CONFIG")
                comparison = {k: report[k] for k in ("dataset_sha256", "raw_snapshot",
                    "raw_daily_rows", "windows", "tables", "root_row_counts")}
                require(scale not in comparable or comparable[scale] == comparison,
                        "F02_OUTPUT_EQUIVALENCE")
                comparable[scale] = comparison
                entry = dict(arm_index=index, run_id=config["run_id"], status="COMPLETE")
                if opt_mode is not None:
                    entry["scale"] = scale
                    entry["optimization_mode"] = opt_mode
                results.append(entry)
                require(self.clock() < arm_deadline, "F02_DEADLINE")
            exit_attempted = True
            supervisor.ADMISSION_STAGE.set("FINAL_EXIT")
            host.stop(config, ("APP", "PG"))
            require(self.clock() < min(deadline, arm_deadline), "F02_EXIT_UNCONFIRMED")
            exit_confirmed = True
            supervisor.ADMISSION_STAGE.set("FINAL_RECEIPT")
            self.persist("wave.complete.json", dict(status="COMPLETE", arms=results,
                wave_id=r["wave_id"], elapsed_seconds=self.clock()-started))
            require(self.clock() < min(deadline, arm_deadline), "F02_RECEIPT_UNCONFIRMED")
            return dict(status="COMPLETE", arms=results)
        except Exception as exc:
            # No recovery, automatic retry, replacement resource or data deletion.
            stage = supervisor.ADMISSION_STAGE.get()
            try:
                attached = getattr(exc, "factor02_failure_stage", None)
                if attached in supervisor.FAILURE_STAGES:
                    stage = attached
            except Exception:
                pass
            stage = stage if stage in supervisor.FAILURE_STAGES else "UNKNOWN"
            failure = dict(status="UNCONFIRMED", cleanup="RETAINED", wave_id=r["wave_id"],
                           arms=results, failure_stage=stage, **supervisor.safe_failure(exc, stage))
            # A fixed snapshot, not file mtime. Untrusted clocks remain unconfirmed.
            def terminal_timing():
                try:
                    now, epoch = self.clock(), self.epoch()
                    valid = (started is not None and wave is not None
                        and all(type(v) in (int, float) and math.isfinite(v)
                                for v in (started, now, epoch))
                        and now >= started
                        and abs((now-started)-(epoch-wave["started_epoch"])) <= 5)
                except Exception:
                    valid = False
                return dict(monotonic=now if valid else "UNCONFIRMED",
                            epoch=epoch if valid else "UNCONFIRMED",
                            elapsed_seconds=now-started if valid else "UNCONFIRMED")
            trusted_start = (wave is not None and type(started) in (int, float)
                and math.isfinite(started) and type(wave.get("started_epoch")) in (int, float)
                and math.isfinite(wave["started_epoch"]))
            failure["wave_started_epoch"] = (wave["started_epoch"] if trusted_start
                                             else "UNCONFIRMED")
            failure["wave_started_monotonic"] = started if trusted_start else "UNCONFIRMED"
            failure["first_failure"] = terminal_timing()
            if not any(key in host.owned for key in ("evidence", "fallback")):
                failure["termination"] = terminal_timing()
                return dict(failure, evidence="UNCONFIRMED", wave_closure="UNCONFIRMED",
                            exit="NOT_CREATED")
            if config.get("app_id") and not exit_confirmed:
                try:
                    revoke = dict(state="REVOKED", run_id=config["run_id"])
                    id_dir = config.get("identity_host_dir")
                    id_file = Path(id_dir)/"identity.json" if id_dir else None
                    if id_file is not None and id_file.is_file():
                        sealed = runtime.read_identity(id_file).values()
                        if sealed.get("run_id") == config["run_id"]:
                            revoke = dict(sealed, state="REVOKED", observed_epoch=self.epoch())
                    supervisor.renew_lease(Path(r["evidence"])/config["lease_name"], revoke)
                    failure["lease_revocation"] = "CONFIRMED"
                except Exception:
                    failure["lease_revocation"] = "UNCONFIRMED"
            try:
                if not exit_attempted:
                    exit_attempted = True
                    supervisor.ADMISSION_STAGE.set("FINAL_EXIT")
                    host.stop(config, ("APP", "PG"))
                    require(not config.get("unconfirmed_creation"), "F02_EXIT_UNCONFIRMED")
                    limit = supervisor.DOCKER_DEADLINE.get()
                    require(limit is None or self.clock() < limit, "F02_EXIT_UNCONFIRMED")
                    exit_confirmed = True
                require(exit_confirmed, "F02_EXIT_UNCONFIRMED")
                failure["exit"] = "CONFIRMED"
            except Exception as exit_error:
                failure["exit"] = "UNCONFIRMED"
                failure["exit_failure"] = supervisor.safe_failure(exit_error, "FINAL_EXIT")
            failure["termination"] = terminal_timing()
            supervisor.ADMISSION_STAGE.set("FINAL_RECEIPT")
            try:
                self.persist("launcher.failure.json", failure)
            except Exception:
                failure["evidence"] = "UNCONFIRMED"
            try:
                blocked = Path(r["evidence"])/"wave.blocked.json"
                try:
                    host.require_owned("evidence")
                    existing = blocked.exists()
                except Exception:
                    existing = False
                if not existing:
                    self.persist("wave.blocked.json", failure)
                else:
                    value = read_record(blocked)
                    require(value.get("status") == "UNCONFIRMED" and (
                        value.get("wave_id") == r["wave_id"] or (
                            value.get("run_id") == config.get("run_id")
                            and value.get("arm_index") == config.get("arm_index"))),
                            "F02_RECEIPT_UNCONFIRMED")
                failure["wave_closure"] = "CONFIRMED"
            except Exception:
                failure["wave_closure"] = "UNCONFIRMED"
            return failure
        finally:
            supervisor.RESULT_WRITER.reset(writer_token)
            supervisor.OUTPUT_GUARD.reset(storage_token)
            if token is not None:
                supervisor.DOCKER_DEADLINE.reset(token)


def main():
    from scripts.factor02_runner import main as run

    return run()


if __name__ == "__main__":
    raise SystemExit(main())
