"""FACTOR-02 only, one reviewed eight-hour baseline wave. Import is inert.

No live approval exists in this revision. Both source-controlled gates must be
reviewed before --execute can reach any file/resource creation. Offline tests
replace Host methods; they do not issue operational leases or create resources.
"""

import argparse
import json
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
APPROVED_WAVE_ID = None
SCALES = ("Smoke",)*3 + ("Small",)*3 + ("Medium",)*3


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
    runtime.require_policy()
    require(APPROVED_WAVE_ID is not None and record.get("wave_id") == APPROVED_WAVE_ID,
            "F02_WAVE_NOT_AUTHORIZED")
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
    for index in range(((config["arm_index"]-1)//3)*3+1, config["arm_index"]):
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

    def identity(self):
        from scripts.factor02_cpd_admission import repository_facts

        r = self.record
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
        from scripts.diagnostics.factor_recovery_r6_host_disk_guard import checked_host_path

        r = self.record
        for key in ("evidence", "fallback", "private"):
            path = Path(r[key])
            if not path.parent.exists():
                # Only the explicitly authorized immediate output parent.
                checked_host_path(path.parent.parent, directory=True)
                path.parent.mkdir(mode=0o700)
            checked_host_path(path.parent, directory=True)
            path.mkdir(mode=0o700)  # Exclusive. Existing/torn attempts cannot restart.
        # A tiny, exclusive, read-back write proves both admitted output paths.
        for key in ("evidence", "fallback"):
            path = Path(r[key])/"write-proof.json"
            proof = dict(wave_id=r["wave_id"], writable=True)
            write_new(path, proof)
            require(read_record(path) == proof, "F02_OUTPUT_FAILED")
        secret_dir = Path(r["private"])/"secrets"
        secret_dir.mkdir(mode=0o755)  # App UID can read the RO mounted directory.
        path = secret_dir/"pg-password"
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o444)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(secrets.token_hex(32))
            stream.flush()
            os.fsync(stream.fileno())
        return str(secret_dir)

    def preflight(self):
        r = self.record
        facts = supervisor.host_preflight(r["vhdx"], r["evidence"], r["fallback"])
        facts["physical_disks"] = physical_disks(r["vhdx"], r["evidence"], r["fallback"])
        return facts

    def reserve(self, host):
        r = self.record
        write_new(Path(r["fallback"])/"wave-reserved.json", dict(
            wave_id=r["wave_id"], authorization_sha256=runtime.digest(r)))
        return supervisor.open_wave(r["evidence"], host)

    def persist(self, name, value):
        return supervisor.persist_result(Path(self.record["evidence"])/name,
                                         self.record["fallback"], value)

    def volume(self, config):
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
        # One bounded readiness operation; no App retry and no failed exec replay.
        script = ('for i in 1 2 3 4 5 6 7 8 9 10; do '
            'pg_isready -q -U factor02_owner -d factor02_control_test && exit 0; '
            'sleep 0.2; done; exit 1')
        supervisor.docker("exec", config["pg_id"], "sh", "-c", script)
        observer = supervisor.LiveObservation(dict(config, run_id=str(uuid4()),
            output_name="ready.json"), self.record["evidence"], self.record["fallback"])
        value = json.loads(observer.query("SELECT json_build_object('version',"
            "current_setting('server_version_num')::int/10000,'marker',"
            "current_setting('v14.test_instance',true),'system_identifier',"
            "(SELECT system_identifier::text FROM pg_control_system()),"
            "'shared_buffers',pg_size_bytes(current_setting('shared_buffers')),"
            "'work_mem',pg_size_bytes(current_setting('work_mem')),"
            "'max_connections',current_setting('max_connections')::int,"
            "'autovacuum',current_setting('autovacuum'))", "factor02_control_test"))
        require(value.get("version") == 17 and value.get("marker") == config["marker"]
                and re.fullmatch(r"[1-9][0-9]*", value.get("system_identifier", ""))
                and value.get("shared_buffers") == GIB//2 and value.get("work_mem") == 4*1024**2
                and value.get("max_connections") == 20 and value.get("autovacuum") == "on",
                "F02_PG_CONFIGURATION")
        databases = observer.query("SELECT datname FROM pg_database", "factor02_control_test")
        require(set(databases.splitlines()) == {
                    "template0", "template1", "postgres", "factor02_control_test"},
                "F02_UNEXPECTED_DATABASES")
        return value["system_identifier"]

    def seal(self, config):
        path = Path(config["identity_host_dir"])
        path.mkdir(mode=0o755)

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
        runtime.seal_created_identity(config, app, pg)
        expected = runtime.read_identity(Path(config["identity_host_dir"])/"identity.json")
        runtime.verify_runtime(config, self.inspect(config, "APP"), self.inspect(config, "PG"),
                               expected)

    def monitor(self, config):
        r = self.record
        return supervisor.monitor(config, r["evidence"], r["fallback"],
                                   Path(r["evidence"])/f'supervisor-{config["arm_index"]}.json')

    def result(self, config):
        return read_record(Path(self.record["evidence"])/config["output_name"], limit=16*1024**2)

    def stop(self, config, roles):
        token = supervisor.DOCKER_DEADLINE.set(min(
            supervisor.DOCKER_DEADLINE.get() or float("inf"), time.monotonic()+330))
        try:
            confirmed = True
            for role in roles:
                if not config.get(role.lower()+"_id"):
                    continue
                try:
                    value = self.inspect(config, role)
                    if value["State"]["Running"]:
                        supervisor.docker("stop", "--timeout", "10", value["Id"], timeout=15)
                    actual = self.inspect(config, role)
                    require(not actual["State"]["Running"] and actual["State"]["Pid"] == 0,
                            "F02_EXIT_UNCONFIRMED")
                except Exception:
                    confirmed = False  # Try the other owned role once; never retry this one.
            require(confirmed, "F02_EXIT_UNCONFIRMED")
        finally:
            supervisor.DOCKER_DEADLINE.reset(token)


class Launcher:
    def __init__(self, record, host=None, *, clock=time.monotonic, epoch=time.time):
        self.record, self.host = record, host if host is not None else Host(record)
        self.clock, self.epoch = clock, epoch

    def run(self):
        r, host = self.record, self.host
        authorize(r)  # Before any mutation, including evidence directory creation.
        host.identity()
        config, started, wave, results, comparable = {}, None, None, [], {}
        exit_attempted = False
        try:
            secret = host.prepare()
            initial = host.preflight()
            # Original launch floors; ResourceGuard remains the live authority.
            require(initial["host_ram_free"] >= 10*GIB and initial["docker_ram"] >= 9*GIB
                    and initial["docker_cpus"] >= 4 and initial["evidence_free"] >= 8*GIB
                    and initial["fallback_free"] >= GIB, "F02_RESOURCE_DEFERRED")
            ids = initial["identity"]
            require(ids["fallback_volume"] not in (ids["volume"], ids["evidence_volume"]),
                    "F02_FALLBACK_VOLUME_NOT_INDEPENDENT")
            wave = host.reserve(initial)
            started = wave["started_monotonic"]
            deadline = started+8*3600
            config = dict(wave_id=r["wave_id"], harness_sha=r["harness_sha"],
                app_image=runtime.CANDIDATE_POLICY["APP"], pg_image=runtime.CANDIDATE_POLICY["PG"],
                pg_volume="factor02-"+UUID(r["wave_id"]).hex, marker=r["wave_id"],
                source_host_dir=r["source"], evidence_host_dir=r["evidence"],
                secret_host_dir=secret, vhdx=r["vhdx"], physical_disks=initial["physical_disks"])
            token = supervisor.DOCKER_DEADLINE.set(deadline)
            try:
                host.volume(config)
                config["pg_id"] = host.create(config, "PG")
                host.start(config, "PG")
                config["system_identifier"] = host.ready(config)
                for index, scale in enumerate(SCALES, 1):
                    require(not any((Path(r[k])/"cancel.request").exists()
                                    for k in ("evidence", "fallback")), "F02_USER_CANCEL")
                    duration = (1800, 2700, 4500)[(index-1)//3]
                    require(self.clock()+duration < deadline, "F02_INSUFFICIENT_REMAINING_BUDGET")
                    # Preserve one absolute Wave clock; no pause/restart/replacement.
                    require(abs((self.clock()-started)-(self.epoch()-wave["started_epoch"])) <= 5,
                            "F02_WAVE_CLOCK_CHANGED")
                    config.update(arm_index=index, scale=scale, run_id=str(uuid4()),
                        output_name=f"arm-{index}.json", lease_name=f"lease-{index}.json",
                        identity_host_dir=str(Path(r["private"])/f"identity-{index}"),
                        hard_deadline_epoch=self.epoch()+min(duration, deadline-self.clock())-1)
                    config.pop("app_id", None)
                    host.arm_preflight(config, wave)
                    host.seal(config)  # Empty dedicated directory before Docker create.
                    config["app_id"] = host.create(config, "APP")
                    require(config["app_id"] != config["pg_id"], "F02_APP_IDENTITY")
                    host.bind(config)  # create -> full ID -> seal -> inspect -> start.
                    # Both startup and full collect consume the unchanged arm clock.
                    host.start(config, "APP")
                    result = host.monitor(config)
                    require(result.get("status") == "COMPLETE" and result.get("cleanup")
                            == "CONFIRMED_OWNED_DATABASE_ABSENT", "F02_ARM_FAILED_RETAINED")
                    report = host.result(config)
                    require(report["run_id"] == config["run_id"]
                            and report["factor02"]["status"] == "COMPLETE"
                            and report["factor02"]["commit"] == "CONFIRMED"
                            and report["runs"][0]["job_status"] == "SUCCESS"
                            and report["runs"][0]["publication_state"] == "PUBLISHED",
                            "F02_TERMINAL_NOT_SUCCESS")
                    comparison = {k: report[k] for k in ("dataset_sha256", "raw_snapshot",
                        "raw_daily_rows", "windows", "tables", "root_row_counts")}
                    require(scale not in comparable or comparable[scale] == comparison,
                            "F02_OUTPUT_EQUIVALENCE")
                    comparable[scale] = comparison
                    results.append(dict(arm_index=index, run_id=config["run_id"],
                                        status="COMPLETE"))
                exit_attempted = True
                host.stop(config, ("APP", "PG"))
                host.persist("wave.complete.json", dict(status="COMPLETE", arms=results,
                    wave_id=r["wave_id"], elapsed_seconds=self.clock()-started))
                return dict(status="COMPLETE", arms=results)
            finally:
                supervisor.DOCKER_DEADLINE.reset(token)
        except Exception as exc:
            # No recovery, automatic retry, replacement resource or data deletion.
            failure = dict(status="UNCONFIRMED", cleanup="RETAINED", wave_id=r["wave_id"],
                           error_class=type(exc).__name__, error_code="F02_LAUNCH_FAILED")
            if config.get("app_id"):
                try:
                    supervisor.renew_lease(Path(r["evidence"])/config["lease_name"],
                        dict(state="REVOKED", run_id=config["run_id"]))
                    failure["lease_revocation"] = "CONFIRMED"
                except Exception:
                    failure["lease_revocation"] = "UNCONFIRMED"
            try:
                require(not exit_attempted, "F02_EXIT_UNCONFIRMED")
                exit_attempted = True
                host.stop(config, ("APP", "PG"))
                failure["exit"] = "CONFIRMED"
            except Exception:
                failure["exit"] = "UNCONFIRMED"
            try:
                host.persist("launcher.failure.json", failure)
                if not (Path(r["evidence"])/"wave.blocked.json").exists():
                    host.persist("wave.blocked.json", failure)
            except Exception:
                failure["evidence"] = "UNCONFIRMED"
            return failure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", type=Path, required=True,
                        help="independent owner authorization record; no approval switch")
    args = parser.parse_args()
    try:
        result = Launcher(read_record(args.execute)).run()
    except Exception:
        result = dict(status="HOLD", error_code="F02_WAVE_NOT_AUTHORIZED")
    print(json.dumps(result))
    return 0 if result["status"] == "COMPLETE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
