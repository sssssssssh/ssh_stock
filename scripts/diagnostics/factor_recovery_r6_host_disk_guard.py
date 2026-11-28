"""Standalone Windows host disk preflight and diagnostic monitor."""
import argparse
import ctypes
import datetime as dt
import json
import math
import os
import re
import shutil
import stat as stat_module
import subprocess
import time
from pathlib import Path

GIB = 1024 ** 3
PREFLIGHT_MIN = 20 * GIB
CRITICAL_MIN = 10 * GIB
STOP_TIMEOUT = 15
LOG_MIN = GIB
APP_PREFIX = "ssh-stock-factor-recovery-app-"
APP_IMAGE = "ssh-stock-factor-recovery-app:"
VOLUME_GUID = r"\\\\\?\\Volume\{[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\}\\"
STOP_CONTRACT = {"init": True, "signal": "SIGTERM", "timeout_seconds": 10}


def volume_type(root):
    if os.name != "nt":
        raise OSError("Windows host required")
    api = ctypes.windll.kernel32.GetDriveTypeW
    api.argtypes = [ctypes.c_wchar_p]
    api.restype = ctypes.c_uint
    return api(str(root))


def volume_identity(root):
    if os.name != "nt":
        raise OSError("Windows host required")
    buf = ctypes.create_unicode_buffer(32768)
    api = ctypes.windll.kernel32.GetVolumeNameForVolumeMountPointW
    api.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint]
    api.restype = ctypes.c_int
    if not api(str(root), buf, len(buf)):
        raise OSError("cannot resolve volume identity")
    return buf.value


def fixed_volume(path, volume, drive_type, identity):
    if str(path).startswith(("\\\\", "//")):
        raise ValueError("network path forbidden")
    root = volume(str(path))
    if not isinstance(root, str) or not root.strip() or root.startswith(("\\\\", "//")):
        raise ValueError("unknown or network volume")
    kind = drive_type(root)
    key = identity(root)
    if (type(kind) is not int or kind != 3 or not isinstance(key, str)
            or not re.fullmatch(VOLUME_GUID, key, re.I)):
        raise ValueError("local fixed volume required")
    return {"root": root, "identity": key.casefold(), "drive_type": kind}


def disk_metrics(root, disk_usage):
    usage = disk_usage(root)
    total, free = usage.total, usage.free
    if (type(total) is not int or type(free) is not int or total <= 0
            or free < 0 or free > total):
        raise ValueError("invalid host metrics")
    return {"total_bytes": total, "free_bytes": free}


def volume_root(path):
    if os.name != "nt":
        raise OSError("Windows host required")
    path = os.path.realpath(path)
    buf = ctypes.create_unicode_buffer(32768)
    api = ctypes.windll.kernel32.GetVolumePathNameW
    api.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint]
    api.restype = ctypes.c_int
    if not api(path, buf, len(buf)):
        raise OSError("cannot resolve host volume")
    if not buf.value:
        raise OSError("empty host volume")
    return buf.value


def checked_host_path(value, *, directory=False):
    """Reject links/reparse points before resolving; never follow a storage alias."""
    text = str(value)
    path = Path(text)
    if (not text.strip() or text.startswith(("\\\\", "//")) or not path.is_absolute()
            or any(ord(c) < 32 for c in text) or ".." in path.parts
            or any(":" in p or p.endswith((".", " ")) for p in path.parts[1:])):
        raise ValueError("absolute local host path required")
    for part in (*reversed(path.parents), path):
        metadata = part.lstat()
        if (stat_module.S_ISLNK(metadata.st_mode)
                or getattr(metadata, "st_file_attributes", 0) & 0x400):
            raise ValueError("host links or reparse points forbidden")
    metadata = path.stat()
    valid = (stat_module.S_ISDIR(metadata.st_mode) if directory
             else stat_module.S_ISREG(metadata.st_mode) and metadata.st_size > 0)
    if not valid:
        raise ValueError("regular nonempty file or directory required")
    return path.resolve(strict=True)


def unique_json(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("ambiguous duplicate JSON key")
        result[key] = value
    return result


def file_metadata(path, stat=os.stat):
    metadata = stat(path)
    values = dict(size=metadata.st_size, device=metadata.st_dev,
                  inode=metadata.st_ino, modified_ns=metadata.st_mtime_ns)
    if any(type(value) is not int or value <= 0 for value in values.values()):
        raise ValueError("nonempty file and exact file identity required")
    return dict(path=str(path), **values)


def fresh_timestamp(observed, instant):
    if (not isinstance(observed, dt.datetime) or observed.utcoffset() is None
            or not isinstance(instant, dt.datetime) or instant.utcoffset() is None
            or not 0 <= (instant - observed).total_seconds() <= 5):
        raise ValueError("invalid clock")


def discover_vhdx(override=None, environ=None, *, volume=volume_root,
                  drive_type=volume_type, identity=volume_identity):
    if override is None:
        appdata = (os.environ if environ is None else environ).get("APPDATA")
        if not isinstance(appdata, str) or not appdata.strip():
            raise ValueError("APPDATA settings required; no legacy fallback")
        settings = checked_host_path(Path(appdata) / "Docker" / "settings-store.json")
        fixed_volume(settings, volume, drive_type, identity)
        if settings.stat().st_size > 1024 * 1024:
            raise ValueError("oversized Docker settings")
        before = file_metadata(settings)
        value = json.loads(settings.read_text(encoding="utf-8"), object_pairs_hook=unique_json)
        if before != file_metadata(settings):
            raise ValueError("Docker settings changed during discovery")
        if type(value) is not dict or type(value.get("CustomWslDistroDir")) is not str:
            raise ValueError("single configured WSL directory required")
        base = checked_host_path(value["CustomWslDistroDir"], directory=True)
        override = base / "disk" / "docker_data.vhdx"
    path = checked_host_path(override)
    if path.suffix.casefold() != ".vhdx":
        raise ValueError("VHDX extension required")
    fixed_volume(path, volume, drive_type, identity)
    return path


def sample(path, *, disk_usage=shutil.disk_usage, stat=os.stat, volume=volume_root,
           drive_type=volume_type, identity=volume_identity,
           now=lambda: dt.datetime.now(dt.timezone.utc),
           checked_at=lambda: dt.datetime.now(dt.timezone.utc)):
    observed = now()
    before = file_metadata(path, stat)
    info = fixed_volume(path, volume, drive_type, identity)
    metrics = disk_metrics(info["root"], disk_usage)
    if (before != file_metadata(path, stat)
            or info != fixed_volume(path, volume, drive_type, identity)):
        raise ValueError("VHDX identity changed during observation")
    instant = checked_at()
    fresh_timestamp(observed, instant)
    return {"observed_at_utc": observed.astimezone(dt.timezone.utc).isoformat(),
            "vhdx_path": str(path), "host_volume_root": info["root"],
            "host_volume_total_bytes": metrics["total_bytes"],
            "host_volume_free_bytes": metrics["free_bytes"],
            "vhdx_file_size_bytes": before["size"], "vhdx_file_identity": before,
            "vhdx_volume": dict(info, **metrics)}


def safe_directory(run_dir, path):
    if str(run_dir).startswith(("\\\\", "//")):
        raise ValueError("network path forbidden")
    directory = Path(run_dir).resolve(strict=True)
    if not directory.is_dir() or directory == path or path in directory.parents:
        raise ValueError("invalid host run directory")
    return directory


def host_layout(run_dir, fallback_dir, path, volume, drive_type, identity, disk_usage):
    directory = safe_directory(run_dir, path)
    fallback = safe_directory(fallback_dir, path)
    info = [fixed_volume(p, volume, drive_type, identity) for p in (path, directory, fallback)]
    if len({item["identity"] for item in info}) != 3:
        raise ValueError("three distinct host volumes required")
    for item in info[1:]:
        item.update(disk_metrics(item["root"], disk_usage))
        if item["free_bytes"] < LOG_MIN:
            raise ValueError("insufficient log volume space")
    return directory, fallback, info


def preflight(run_dir, *, fallback_dir, vhdx=None, volume=volume_root,
              drive_type=volume_type, identity=volume_identity,
              disk_usage=shutil.disk_usage, **deps):
    if str(vhdx).startswith(("\\\\", "//")):
        raise ValueError("network path forbidden")
    path = discover_vhdx(vhdx, volume=volume, drive_type=drive_type, identity=identity)
    directory, _, info = host_layout(run_dir, fallback_dir, path, volume, drive_type,
                                     identity, disk_usage)
    record = {"schema": "r6_host_disk_preflight_v1", "status": "failed",
              "observed_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "vhdx_path": str(path), "host_volume_root": None,
              "host_volume_total_bytes": None, "host_volume_free_bytes": None,
              "vhdx_file_size_bytes": None, "minimum_free_bytes": PREFLIGHT_MIN,
              "primary_log_volume": info[1], "fallback_log_volume": info[2],
              "vhdx_volume": info[0]}
    try:
        record.update(sample(path, volume=volume, disk_usage=disk_usage,
                             drive_type=drive_type, identity=identity, **deps))
        _, _, after = host_layout(run_dir, fallback_dir, path, volume, drive_type,
                                  identity, disk_usage)
        keys = ("root", "identity", "drive_type")
        expected = [{k: item[k] for k in keys} for item in info]
        actual = [{k: item[k] for k in keys} for item in after]
        if actual != expected or {k: record["vhdx_volume"][k] for k in keys} != expected[0]:
            raise ValueError("host layout changed during preflight")
        if record["vhdx_file_identity"] != file_metadata(path, deps.get("stat", os.stat)):
            raise ValueError("VHDX file changed during preflight")
        clock = deps.get("checked_at", lambda: dt.datetime.now(dt.timezone.utc))
        fresh_timestamp(dt.datetime.fromisoformat(record["observed_at_utc"]), clock())
        record.update(primary_log_volume=after[1], fallback_log_volume=after[2])
        if record["host_volume_free_bytes"] >= PREFLIGHT_MIN:
            record["status"] = "passed"
    except Exception as exc:
        record["error"] = type(exc).__name__
    temp = directory / (".preflight-" + str(os.getpid()) + ".tmp")
    try:
        with temp.open("x", encoding="utf-8") as f:
            json.dump(record, f, sort_keys=True)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, directory / "host_disk_preflight.json")
    finally:
        if temp.exists():
            temp.unlink()
    return record


def validate_target(target, pg_targets):
    if (not isinstance(target, str) or not target.startswith(APP_PREFIX)
            or not re.fullmatch(re.escape(APP_PREFIX) + r"[A-Za-z0-9][A-Za-z0-9_.-]{0,90}",
                                target)):
        raise ValueError("explicit app target required")
    if not pg_targets or any(not isinstance(x, str) or not x for x in pg_targets):
        raise ValueError("explicit PostgreSQL identities required")
    t = target.casefold()
    if "postgres" in t or re.search(r"(^|[-_.])pg([0-9]|[-_.]|$)", t):
        raise ValueError("PostgreSQL target forbidden")
    if any(t.startswith(x.casefold()) or x.casefold().startswith(t) for x in pg_targets):
        raise ValueError("PostgreSQL target forbidden")
    # Opaque IDs cannot be classified without runtime inspection; reject them.
    if re.fullmatch(r"[0-9a-fA-F]{12,64}", target):
        raise ValueError("opaque container IDs cannot be verified offline")
    return target


def docker_inspect(target, *, timeout=STOP_TIMEOUT):
    result = subprocess.run(["docker", "inspect", "--type", "container", target],
                            timeout=timeout, check=False, capture_output=True, text=True)
    if result.returncode != 0:
        raise ValueError("inspect failed")
    return json.loads(result.stdout)


def verified_app(target, pg_targets, inspect):
    validate_target(target, pg_targets)
    items = inspect(target)
    if type(items) is not list or len(items) != 1 or type(items[0]) is not dict:
        raise ValueError("invalid inspect")
    item = items[0]
    config, state, host = item.get("Config"), item.get("State"), item.get("HostConfig")
    cid = item.get("Id")
    if (item.get("Name") != "/" + target or not isinstance(cid, str)
            or not re.fullmatch(r"[0-9a-f]{64}", cid)
            or type(config) is not dict or type(state) is not dict
            or state.get("Running") is not True or state.get("Status") != "running"
            or state.get("Dead", False) is not False):
        raise ValueError("invalid app identity or state")
    if (type(host) is not dict or host.get("Init") is not True
            or config.get("StopSignal") != STOP_CONTRACT["signal"]
            or type(config.get("StopTimeout")) is not int
            or config["StopTimeout"] != STOP_CONTRACT["timeout_seconds"]):
        raise ValueError("App init/SIGTERM/10-second stop contract required")
    image, labels = config.get("Image"), config.get("Labels")
    if not isinstance(image, str) or not image.startswith(APP_IMAGE) or not image[len(APP_IMAGE):]:
        raise ValueError("unapproved app image")
    if labels is None:
        labels = {}
    if type(labels) is not dict or any(type(k) is not str or type(v) is not str
                                       for k, v in labels.items()):
        raise ValueError("invalid labels")
    if any((k == "purpose" and v == "ssh-stock-factor-recovery")
           or re.search(r"postgres|(^|[-_. /])pg([0-9]|[-_. /]|$)", k + " " + v, re.I)
           for k, v in labels.items()):
        raise ValueError("PostgreSQL labels forbidden")
    if any(cid.startswith(x.casefold()) or x.casefold().startswith(cid) for x in pg_targets):
        raise ValueError("PostgreSQL identity forbidden")
    return cid


def graceful_exit(items, target):
    """A successful stop command alone is never proof of a graceful App exit."""
    if (not isinstance(target, str) or not re.fullmatch(r"[0-9a-f]{64}", target)
            or type(items) is not list or len(items) != 1 or type(items[0]) is not dict
            or items[0].get("Id") != target):
        return False
    state = items[0].get("State")
    return (type(state) is dict and state.get("Status") == "exited"
            and state.get("Running") is False and state.get("Dead") is False
            and state.get("OOMKilled") is False and state.get("Error") == ""
            and type(state.get("ExitCode")) is int and state["ExitCode"] >= 0
            and state["ExitCode"] != 137)


def docker_stop(target, timeout, *, app_container=None, pg_targets=(), inspect=docker_inspect,
                monotonic=time.monotonic, stop=None):
    """Reverify and stop only the pinned App ID; all readbacks share the 15s budget.

    The optional stop callback is an offline test adapter. Runtime uses subprocess
    with the remaining budget, including both immutable-ID inspect calls.
    """
    try:
        if (not isinstance(target, str) or not re.fullmatch(r"[0-9a-f]{64}", target)
                or type(timeout) not in (int, float) or not math.isfinite(timeout)
                or not 0 < timeout <= STOP_TIMEOUT):
            return False
        start = monotonic()

        def remaining():
            elapsed = monotonic() - start
            if not math.isfinite(elapsed) or not 0 <= elapsed < timeout:
                raise TimeoutError("App stop budget exhausted")
            return timeout - elapsed

        def readback():
            budget = remaining()
            return (docker_inspect(target, timeout=budget) if inspect is docker_inspect
                    else inspect(target))

        if verified_app(app_container, pg_targets, lambda _: readback()) != target:
            return False
        budget = remaining()
        if stop is None:
            result = subprocess.run(["docker", "stop", "--timeout", "10", target],
                                    timeout=budget, check=False, capture_output=True)
            success = result.returncode == 0
        else:
            success = stop(target, budget) is True
        if not success:
            return False
        items = readback()
        remaining()
        return graceful_exit(items, target)
    except Exception:
        return False


def process_alive(pid):
    if os.name != "nt":
        raise OSError("Windows host required")
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.restype = ctypes.c_void_p
    kernel.GetExitCodeProcess.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    handle = kernel.OpenProcess(0x1000, False, pid)
    if not handle:
        error = ctypes.get_last_error()
        if error == 87:
            return False
        raise OSError("cannot determine runner state")
    code = ctypes.c_ulong()
    try:
        if not kernel.GetExitCodeProcess(handle, ctypes.byref(code)):
            raise OSError("cannot determine runner state")
        return code.value == 259
    finally:
        kernel.CloseHandle(handle)


def append_record(path, record):
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, sort_keys=True, allow_nan=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


class CriticalSample(ValueError):
    pass


def monitor(run_dir, *, fallback_dir, vhdx, runner_pid, app_container, pg_targets, max_duration,
            volume=volume_root, disk_usage=shutil.disk_usage, stat=os.stat,
            now=lambda: dt.datetime.now(dt.timezone.utc), monotonic=time.monotonic,
            sleep=time.sleep, alive=process_alive, stop=None, interval=5,
            inspect=docker_inspect, drive_type=volume_type, identity=volume_identity,
            writer=append_record, stop_monotonic=time.monotonic):
    validate_target(app_container, pg_targets)
    if (type(runner_pid) is not int or runner_pid <= 0 or not math.isfinite(max_duration)
            or max_duration <= 0 or interval != 5):
        raise ValueError("invalid monitor parameters")
    if str(vhdx).startswith(("\\\\", "//")):
        raise ValueError("network path forbidden")
    path = discover_vhdx(vhdx, volume=volume, drive_type=drive_type, identity=identity)
    directory, fallback, layout = host_layout(run_dir, fallback_dir, path, volume, drive_type,
                                             identity, disk_usage)
    container_id = verified_app(app_container, pg_targets, inspect)

    def write(record, critical=False):
        for location, folder in (("primary", directory), ("fallback", fallback)):
            try:
                writer(folder / "host_disk_monitor.jsonl", dict(record, evidence_location=location))
                return location
            except Exception:
                if not critical:
                    raise
        return None

    def critical_stop(reason):
        base = {"schema": "r6_host_disk_monitor_v1", "app_container_id": container_id}
        write(dict(base, event="critical", reason=reason), critical=True)
        write(dict(base, event="stop_attempt", timeout_seconds=STOP_TIMEOUT, grace_seconds=10,
                   stop_contract=dict(STOP_CONTRACT)), critical=True)
        try:
            success = docker_stop(container_id, STOP_TIMEOUT, app_container=app_container,
                                  pg_targets=pg_targets, inspect=inspect, stop=stop,
                                  monotonic=stop_monotonic)
        except Exception:
            success = False
        write(dict(base, event="stop_result", success=success, grace_seconds=10,
                   stop_contract=dict(STOP_CONTRACT)), critical=True)
        return 1

    try:
        if alive(runner_pid) is not True:
            return critical_stop("RUNNER_NOT_ALIVE_AT_START")
    except Exception:
        return critical_stop("RUNNER_LIVENESS_FAILED")

    def finish_at_limit():
        try:
            live = alive(runner_pid)
        except Exception:
            raise CriticalSample("RUNNER_LIVENESS_FAILED") from None
        if type(live) is not bool:
            raise CriticalSample("RUNNER_LIVENESS_FAILED")
        if live:
            raise CriticalSample("MAX_DURATION_EXPIRED")
        return 0

    def tick():
        value = monotonic()
        if type(value) not in (int, float) or not math.isfinite(value):
            raise CriticalSample("STALE_SAMPLE")
        return value

    try:
        start = tick()
    except Exception:
        return critical_stop("STALE_SAMPLE")
    deadline, first = start, True
    previous_file = None
    while True:
        try:
            if not first:
                live = alive(runner_pid)
                if type(live) is not bool:
                    raise CriticalSample("RUNNER_LIVENESS_FAILED")
                if not live:
                    return 0
            before = tick()
            if not first and before > deadline:
                raise CriticalSample("STALE_SAMPLE")
            if before - start >= max_duration:
                return finish_at_limit()
            data = sample(path, disk_usage=disk_usage, stat=stat, volume=volume, now=now,
                          drive_type=drive_type, identity=identity, checked_at=now)
            metadata = data["vhdx_file_identity"]
            if (any(data["vhdx_volume"][k] != layout[0][k]
                    for k in ("root", "identity", "drive_type"))
                    or previous_file is not None and (
                        any(metadata[k] != previous_file[k] for k in ("path", "device", "inode"))
                        or metadata["size"] < previous_file["size"]
                        or metadata["modified_ns"] < previous_file["modified_ns"])):
                raise CriticalSample("VHDX_IDENTITY_CHANGED")
            previous_file = metadata
            if tick() >= deadline + interval:
                raise CriticalSample("STALE_SAMPLE")
            data.update(schema="r6_host_disk_monitor_v1", event="sample")
            write(data)
            if data["host_volume_free_bytes"] < CRITICAL_MIN:
                raise CriticalSample("CRITICAL_FREE_SPACE")
            if tick() - start >= max_duration:
                return finish_at_limit()
            deadline += interval
            remaining = min(deadline, start + max_duration) - tick()
            if remaining <= 0:
                raise CriticalSample("STALE_SAMPLE")
            sleep(remaining)
            first = False
        except Exception as exc:
            return critical_stop(str(exc) if isinstance(exc, CriticalSample) else "SAMPLE_FAILED")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("preflight")
    p.add_argument("--run-dir", required=True)
    p.add_argument("--vhdx")
    p.add_argument("--fallback-dir", required=True)
    m = sub.add_parser("monitor")
    m.add_argument("--run-dir", required=True)
    m.add_argument("--vhdx")
    m.add_argument("--fallback-dir", required=True)
    m.add_argument("--runner-pid", type=int, required=True)
    m.add_argument("--app-container", required=True)
    m.add_argument("--pg-container", action="append", required=True)
    m.add_argument("--max-duration", type=float, required=True)
    args = parser.parse_args()
    if args.command == "preflight":
        return 0 if preflight(args.run_dir, fallback_dir=args.fallback_dir,
                              vhdx=args.vhdx)["status"] == "passed" else 1
    return monitor(args.run_dir, fallback_dir=args.fallback_dir, vhdx=args.vhdx,
                   runner_pid=args.runner_pid,
                   app_container=args.app_container, pg_targets=args.pg_container,
                   max_duration=args.max_duration)


if __name__ == "__main__":
    raise SystemExit(main())
