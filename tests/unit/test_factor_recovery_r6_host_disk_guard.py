import ast
import copy
import datetime as dt
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts.diagnostics import factor_recovery_r6_host_disk_guard as guard


def guid(root):
    digit = {"VHDX": "1", "RUN": "2", "FALLBACK": "3", "fixed": "4"}.get(root, "5")
    return "\\\\?\\Volume{" + digit * 8 + "-" + digit * 4 + "-" + digit * 4 + "-" + digit * 4 \
        + "-" + digit * 12 + "}\\"


@pytest.fixture(autouse=True)
def forbid_live_calls(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("offline tests forbid live subprocess and Windows APIs")
    monkeypatch.setattr(guard.subprocess, "run", forbidden)


def discover(path=None, **kwargs):
    return guard.discover_vhdx(path, volume=lambda p: "fixed",
                               drive_type=lambda r: 3, identity=guid, **kwargs)


def volumes(path):
    if "disk.vhdx" in str(path):
        return "VHDX"
    return "FALLBACK" if "fallback" in Path(path).parts else "RUN"


APP = guard.APP_PREFIX + "offline-test"
CID = "a" * 64
PG = ["ssh-stock-factor-recovery-pg17-offline", "b" * 64]


def inspected(target):
    return [{"Id": CID, "Name": "/" + APP,
             "HostConfig": {"Init": True},
             "Config": {"Image": guard.APP_IMAGE + "offline", "Labels": {},
                        "StopSignal": "SIGTERM", "StopTimeout": 10},
             "State": {"Running": True, "Status": "running", "Dead": False}}]


def test_next19_missing_init_cannot_be_verified():
    items = inspected(APP)
    del items[0]["HostConfig"]["Init"]
    with pytest.raises(ValueError):
        guard.verified_app(APP, PG, lambda _: items)


def exited(code=0, **state):
    return [{"Id": CID, "State": {**dict(Status="exited", Running=False, Dead=False,
                                       OOMKilled=False, Error="", ExitCode=code), **state}}]


def preflight(tmp_path, **kwargs):
    (tmp_path / "disk.vhdx").write_bytes(b"offline-vhdx")
    fallback = tmp_path / "fallback"
    fallback.mkdir(exist_ok=True)
    options = dict(fallback_dir=fallback, vhdx=tmp_path / "disk.vhdx", volume=volumes,
                   drive_type=lambda root: 3, identity=guid,
                   disk_usage=usage(30 * guard.GIB), stat=stat())
    options.update(kwargs)
    return guard.preflight(tmp_path, **options)


def usage(free):
    return lambda root: SimpleNamespace(total=1000 * guard.GIB, free=free)


def stat(size=123):
    return lambda path: SimpleNamespace(st_size=size, st_dev=1, st_ino=2, st_mtime_ns=3)


def test_discovery(tmp_path):
    path = tmp_path / "override.vhdx"
    path.write_bytes(b"offline-vhdx")
    assert discover(path) == path
    with pytest.raises(ValueError):
        guard.discover_vhdx(environ={})


@pytest.mark.parametrize("free,expected", [(20 * guard.GIB, "passed"),
                                           (20 * guard.GIB - 1, "failed")])
def test_preflight_boundary(tmp_path, free, expected):
    r = preflight(tmp_path, disk_usage=usage(free))
    assert r["status"] == expected
    assert json.loads((tmp_path / "host_disk_preflight.json").read_text()) == r
    assert r["host_volume_root"] == "VHDX"
    assert r["primary_log_volume"]["identity"] == guid("RUN").casefold()
    assert r["fallback_log_volume"]["identity"] == guid("FALLBACK").casefold()
    assert r["vhdx_volume"]["free_bytes"] == free


def test_host_not_evidence(tmp_path):
    def disk(root):
        return SimpleNamespace(total=1000 * guard.GIB,
                               free=(5 if root == "VHDX" else 900) * guard.GIB)
    assert preflight(tmp_path, disk_usage=disk)["status"] == "failed"


@pytest.mark.parametrize("bad_stat,bad_usage", [
    (lambda p: (_ for _ in ()).throw(FileNotFoundError()), usage(30 * guard.GIB)),
    (stat(0), usage(30 * guard.GIB)),
    (stat(), lambda p: (_ for _ in ()).throw(OSError())),
    (stat(), lambda p: SimpleNamespace(total=100, free="unknown")),
])
def test_invalid_metrics(tmp_path, bad_stat, bad_usage):
    def disk(root):
        return bad_usage(root) if root == "VHDX" else usage(30 * guard.GIB)(root)
    assert preflight(tmp_path, disk_usage=disk, stat=bad_stat)["status"] == "failed"


def test_unknown_or_same_volume(tmp_path):
    for resolver in (lambda p: "", lambda p: "same"):
        with pytest.raises(ValueError):
            preflight(tmp_path, volume=resolver)


def run_monitor(tmp_path, free, **kwargs):
    (tmp_path / "disk.vhdx").write_bytes(b"offline-vhdx")
    clock = [0]
    calls = []
    def sleep(n):
        clock[0] += n
    fallback = tmp_path / "fallback"
    fallback.mkdir(exist_ok=True)
    stopped = [False]
    def stop(target, timeout):
        calls.append((target, timeout))
        stopped[0] = True
        return True
    def inspect(target):
        return exited() if stopped[0] else inspected(target)
    options = dict(vhdx=tmp_path / "disk.vhdx", fallback_dir=fallback, runner_pid=1,
                   app_container=APP, pg_targets=PG, max_duration=11, volume=volumes,
                   drive_type=lambda root: 3, identity=guid, inspect=inspect,
                   disk_usage=usage(free), stat=stat(), monotonic=lambda: clock[0], sleep=sleep,
                   alive=lambda pid: True,
                   stop=stop, stop_monotonic=lambda: 0)
    options.update(kwargs)
    result = guard.monitor(tmp_path, **options)
    lines = [json.loads(x) for folder in (tmp_path, fallback)
             if (folder / "host_disk_monitor.jsonl").exists()
             for x in (folder / "host_disk_monitor.jsonl").read_text().splitlines()]
    return result, calls, lines, clock


def test_cadence_and_exact_critical_boundary(tmp_path):
    result, calls, lines, clock = run_monitor(tmp_path, 10 * guard.GIB)
    assert result == 1 and calls == [(CID, guard.STOP_TIMEOUT)] and clock[0] == 11
    assert len(lines) == 6
    assert all(x["event"] == "sample" and x["host_volume_free_bytes"] == 10 * guard.GIB
               and x["vhdx_file_size_bytes"] == 123 for x in lines[:3])
    assert lines[3]["reason"] == "MAX_DURATION_EXPIRED"


@pytest.mark.parametrize("free,reason,samples", [
    (10 * guard.GIB, "MAX_DURATION_EXPIRED", 3),
    (10 * guard.GIB - 1, "CRITICAL_FREE_SPACE", 1),
])
def test_next19_monitor_uses_injected_utc_clock_for_freshness(tmp_path, free, reason, samples):
    instant = dt.datetime(2026, 11, 21, tzinfo=dt.timezone.utc)
    result, calls, lines, _ = run_monitor(tmp_path, free, now=lambda: instant)
    assert lines[0]["event"] == "sample"
    records = [line for line in lines if line["event"] == "sample"]
    assert len(records) == samples
    assert all(record["observed_at_utc"] == instant.isoformat() for record in records)
    reasons = [line["reason"] for line in lines if line["event"] == "critical"]
    assert reasons == [reason] and "SAMPLE_FAILED" not in reasons
    assert result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]


def test_critical_stop(tmp_path):
    result, calls, lines, _ = run_monitor(tmp_path, 10 * guard.GIB - 1)
    assert result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]
    assert [x["event"] for x in lines] == ["sample", "critical", "stop_attempt", "stop_result"]
    for event in lines[-2:]:
        assert event["grace_seconds"] == 10
        assert event["stop_contract"] == {"init": True, "signal": "SIGTERM", "timeout_seconds": 10}
    assert lines[-2]["timeout_seconds"] == 15
    assert lines[-1]["success"] is True


@pytest.mark.parametrize("failure", ["missing", "failed", "stale"])
def test_bad_sample_stops(tmp_path, failure):
    kw = {}
    if failure == "missing":
        kw["stat"] = lambda p: (_ for _ in ()).throw(FileNotFoundError())
    elif failure == "failed":
        def disk(root):
            if root == "VHDX":
                raise OSError()
            return usage(30 * guard.GIB)(root)
        kw["disk_usage"] = disk
    else:
        ticks = iter([0, 0, 5])
        kw["monotonic"] = lambda: next(ticks)
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB, **kw)
    assert result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]
    assert lines[0]["event"] == "critical"


@pytest.mark.parametrize("target", ["", "postgres-db", "pg17", "abc123def456", "--bad"])
def test_pg_and_invalid_targets(target):
    with pytest.raises(ValueError):
        guard.validate_target(target, ["postgres-db", "abc123def456"])


def test_stopped_runner_does_not_sample(tmp_path):
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB, alive=lambda pid: False)
    assert result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]
    assert [line["event"] for line in lines] == ["critical", "stop_attempt", "stop_result"]
    assert lines[0]["reason"] == "RUNNER_NOT_ALIVE_AT_START"


@pytest.mark.parametrize("fault", ["name", "image", "postgres", "label", "pg_role", "stopped",
                                   "malformed", "multiple", "id", "timeout", "failure"])
def test_inspect_rejects_unverified_targets_before_monitoring(tmp_path, fault):
    def inspect(target):
        value = inspected(target)
        if fault == "name":
            value[0]["Name"] = "/" + guard.APP_PREFIX + "another"
        elif fault == "image":
            value[0]["Config"]["Image"] = "unknown:latest"
        elif fault == "postgres":
            value[0]["Config"]["Image"] = "postgres:17-bookworm"
        elif fault == "label":
            value[0]["Config"]["Labels"] = {"purpose": "ssh-stock-factor-recovery"}
        elif fault == "pg_role":
            value[0]["Config"]["Labels"] = {"com.docker.compose.service": "pg17"}
        elif fault == "stopped":
            value[0]["State"] = {"Running": False, "Status": "exited"}
        elif fault == "malformed":
            return {}
        elif fault == "multiple":
            value *= 2
        elif fault == "id":
            value[0]["Id"] = "short-id"
        elif fault == "timeout":
            raise TimeoutError("inspect timeout")
        else:
            raise OSError("inspect failed")
        return value
    with pytest.raises((ValueError, OSError, TimeoutError)):
        run_monitor(tmp_path, 30 * guard.GIB, inspect=inspect,
                    alive=lambda pid: pytest.fail("PID queried before inspect validation"),
                    stop=lambda *_: pytest.fail("unverified target stopped"))
    assert not list(tmp_path.rglob("*.jsonl"))


def test_correct_inspect_returns_only_full_verified_id():
    assert guard.verified_app(APP, PG, inspected) == CID
    with pytest.raises(ValueError):
        guard.verified_app(APP, [CID], inspected)


@pytest.mark.parametrize("target", ["diagnostic-app", "ssh-stock-factor-recovery-pg17-test",
                                    "a" * 64, "b" * 12, guard.APP_PREFIX])
def test_explicit_app_prefix_and_no_opaque_ids(target):
    with pytest.raises(ValueError):
        guard.validate_target(target, PG)


@pytest.mark.parametrize("role", ["VHDX", "RUN", "FALLBACK"])
@pytest.mark.parametrize("kind", [0, 2, 4, 5, None])
def test_every_volume_must_be_local_fixed(tmp_path, role, kind):
    with pytest.raises(ValueError):
        preflight(tmp_path, drive_type=lambda root: kind if root == role else 3)


@pytest.mark.parametrize("pair", [("VHDX", "RUN"), ("VHDX", "FALLBACK"), ("RUN", "FALLBACK")])
def test_aliases_of_same_physical_volume_are_rejected(tmp_path, pair):
    with pytest.raises(ValueError):
        preflight(tmp_path, identity=lambda root: guid("VHDX") if root in pair else guid(root))


@pytest.mark.parametrize("role", ["VHDX", "RUN", "FALLBACK"])
def test_unresolved_volume_identity_is_rejected(tmp_path, role):
    with pytest.raises(ValueError):
        preflight(tmp_path, identity=lambda root: "" if root == role else guid(root))


@pytest.mark.parametrize("key", ["vhdx", "fallback_dir"])
def test_unc_paths_rejected_before_volume_resolution(tmp_path, key):
    with pytest.raises(ValueError):
        preflight(tmp_path, **{key: r"\\server\share\location"})


@pytest.mark.parametrize("role", ["RUN", "FALLBACK"])
@pytest.mark.parametrize("free", [guard.GIB, guard.GIB - 1])
def test_log_volume_free_space_boundaries(tmp_path, role, free):
    def disk(root):
        return usage(free if root == role else 30 * guard.GIB)(root)
    if free < guard.GIB:
        with pytest.raises(ValueError):
            preflight(tmp_path, disk_usage=disk)
    else:
        assert preflight(tmp_path, disk_usage=disk)["status"] == "passed"


@pytest.mark.parametrize("both_fail", [False, True])
def test_log_failure_fallback_and_stop_even_if_both_fail(tmp_path, both_fail):
    attempted = []
    def writer(path, record):
        attempted.append((path, copy.deepcopy(record)))
        if both_fail or path.parent == tmp_path:
            raise OSError("write failed")
        guard.append_record(path, record)
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB, writer=writer)
    assert result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]
    if both_fail:
        assert not lines and any(record["event"] == "stop_result" for _, record in attempted)
    else:
        assert [line["event"] for line in lines] == ["critical", "stop_attempt", "stop_result"]
        assert all(line["evidence_location"] == "fallback" for line in lines)
        assert lines[-1]["success"] is True


def test_runner_exit_after_valid_start_is_normal(tmp_path):
    checks = iter([True, False])
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB,
                                         alive=lambda pid: next(checks))
    assert result == 0 and not calls and len(lines) == 1


@pytest.mark.parametrize("pid", [0, -1, True, "invalid"])
def test_invalid_runner_pid_rejected(tmp_path, pid):
    with pytest.raises(ValueError):
        run_monitor(tmp_path, 30 * guard.GIB, runner_pid=pid)


def test_runner_liveness_query_failure_stops_verified_app(tmp_path):
    def alive(pid):
        raise OSError("cannot query PID")
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB, alive=alive)
    assert result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]
    assert lines[0]["reason"] == "RUNNER_LIVENESS_FAILED"


@pytest.mark.parametrize("duration", [1, 4, 5, 6])
def test_sample_deadlines_never_drift(tmp_path, duration):
    clock, starts = [0], []
    reads = [0]
    def measured_stat(path):
        if reads[0] % 2 == 0:
            starts.append(clock[0])
            clock[0] += duration
        reads[0] += 1
        return stat()(path)
    def sleep(seconds):
        clock[0] += seconds
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB, stat=measured_stat,
                                         monotonic=lambda: clock[0], sleep=sleep)
    if duration < 5:
        assert starts == [0, 5, 10] and result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]
        assert lines[3]["reason"] == "MAX_DURATION_EXPIRED"
    else:
        assert starts == [0] and result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]
        assert lines[0]["reason"] == "STALE_SAMPLE"


@pytest.mark.parametrize("late", [1, 20])
def test_missed_deadline_stops_instead_of_drifting(tmp_path, late):
    clock = [0]
    def late_sleep(seconds):
        clock[0] += seconds + late
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB,
                                         monotonic=lambda: clock[0], sleep=late_sleep)
    assert result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]
    assert [line["event"] for line in lines].count("sample") == 1
    assert lines[1]["reason"] == "STALE_SAMPLE"


def test_durable_records_flush_and_sync(tmp_path, monkeypatch):
    synced = []
    monkeypatch.setattr(guard.os, "fsync", lambda fd: synced.append(fd))
    _, _, lines, _ = run_monitor(tmp_path, 10 * guard.GIB - 1)
    assert len(synced) == len(lines) == 4


def test_source_and_tests_are_utf8_without_bom_and_ast_parse():
    for path in (Path(guard.__file__), Path(__file__)):
        raw = path.read_bytes()
        assert not raw.startswith(b"\xef\xbb\xbf")
        ast.parse(raw.decode("utf-8"))


@pytest.mark.parametrize("value", [None, [], [{}], [None], [{"Config": []}]])
def test_malformed_inspect_fails_closed(value):
    with pytest.raises(ValueError):
        guard.verified_app(APP, PG, lambda target: value)


def test_unc_primary_directory_rejected(tmp_path):
    (tmp_path / "disk.vhdx").write_bytes(b"offline-vhdx")
    with pytest.raises(ValueError):
        guard.preflight(r"\\server\share\run", fallback_dir=tmp_path,
                         vhdx=tmp_path / "disk.vhdx", volume=volumes,
                         drive_type=lambda root: 3, identity=lambda root: root)


def test_liveness_error_after_valid_start_still_stops(tmp_path):
    count = [0]
    def alive(pid):
        count[0] += 1
        if count[0] > 1:
            raise OSError("query failed")
        return True
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB, alive=alive)
    assert result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]
    assert lines[-1]["event"] == "stop_result"


def test_docker_callbacks_use_only_readonly_inspect_and_bounded_id_stop(monkeypatch):
    calls = []
    def run(command, **kwargs):
        calls.append((command, kwargs))
        items = exited(143) if len(calls) == 4 else inspected(APP)
        return SimpleNamespace(returncode=0, stdout=json.dumps(items))
    monkeypatch.setattr(guard.subprocess, "run", run)
    assert guard.verified_app(APP, PG, guard.docker_inspect) == CID
    assert guard.docker_stop(CID, guard.STOP_TIMEOUT, app_container=APP, pg_targets=PG,
                             monotonic=lambda: 0) is True
    assert calls[0][0] == ["docker", "inspect", "--type", "container", APP]
    assert calls[1][0] == ["docker", "inspect", "--type", "container", CID]
    assert calls[2][0] == ["docker", "stop", "--timeout", "10", CID]
    assert calls[3][0] == ["docker", "inspect", "--type", "container", CID]
    assert all(options["timeout"] == guard.STOP_TIMEOUT for _, options in calls)


def test_stop_failure_is_durable_and_nonzero(tmp_path):
    def stop(*_args):
        raise TimeoutError("stop timed out")
    result, _, lines, _ = run_monitor(tmp_path, 10 * guard.GIB - 1, stop=stop)
    assert result == 1 and lines[-1]["success"] is False


@pytest.mark.parametrize("value", [float("nan"), float("inf")])
def test_unusable_monotonic_clock_stops_verified_app(tmp_path, value):
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB, monotonic=lambda: value)
    assert result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]
    assert lines[0]["reason"] == "STALE_SAMPLE"


def limit_setup(stage):
    clock = [0]
    reads = [0]
    limit = 5 if stage == "wake" else 1
    def sleep(seconds):
        clock[0] += seconds
    def measured_stat(path):
        if stage == "sample" and reads[0] % 2 == 0:
            clock[0] += 1
        reads[0] += 1
        return stat()(path)
    return dict(monotonic=lambda: clock[0], sleep=sleep, stat=measured_stat,
                max_duration=limit), clock, limit


@pytest.mark.parametrize("stage", ["wake", "sample"])
def test_r1_limit_still_alive_stops_with_durable_evidence(tmp_path, stage):
    options, clock, limit = limit_setup(stage)
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB, **options)
    assert clock[0] == limit
    assert result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]
    assert [line["event"] for line in lines] == [
        "sample", "critical", "stop_attempt", "stop_result"]
    assert lines[1]["reason"] == "MAX_DURATION_EXPIRED"
    assert all(line["app_container_id"] == CID for line in lines[1:])
    assert lines[-1]["success"] is True


@pytest.mark.parametrize("stage", ["wake", "sample"])
def test_r1_limit_runner_exited_at_boundary_returns_normally(tmp_path, stage):
    options, clock, limit = limit_setup(stage)
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB, **options,
                                         alive=lambda pid: clock[0] < limit)
    assert clock[0] == limit
    assert result == 0 and not calls and [line["event"] for line in lines] == ["sample"]


def test_r1_limit_rechecks_exit_after_loop_liveness_check(tmp_path):
    options, clock, limit = limit_setup("wake")
    checks = iter([True, True, False])
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB, **options,
                                         alive=lambda pid: next(checks))
    assert clock[0] == limit
    assert result == 0 and not calls and [line["event"] for line in lines] == ["sample"]
    assert next(checks, "exhausted") == "exhausted"


@pytest.mark.parametrize("stage", ["wake", "sample"])
@pytest.mark.parametrize("failure", ["query_error", "unknown"])
def test_r1_limit_failed_liveness_cannot_return_success(tmp_path, stage, failure):
    options, clock, limit = limit_setup(stage)
    def alive(pid):
        if clock[0] < limit:
            return True
        if failure == "query_error":
            raise OSError("private liveness error")
        return None
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB, **options, alive=alive)
    assert result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]
    assert lines[1]["event"] == "critical"
    assert "private" not in json.dumps(lines)


@pytest.mark.parametrize("failure", ["false", "timeout"])
def test_r1_limit_stop_failure_is_nonzero_and_recorded(tmp_path, failure):
    options, _, _ = limit_setup("sample")
    calls = []
    def stop(target, timeout):
        calls.append((target, timeout))
        if failure == "timeout":
            raise TimeoutError("stop timed out")
        return False
    result, _, lines, _ = run_monitor(tmp_path, 30 * guard.GIB, **options, stop=stop)
    assert result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]
    assert lines[1]["reason"] == "MAX_DURATION_EXPIRED"
    assert lines[-1]["event"] == "stop_result" and lines[-1]["success"] is False


@pytest.mark.parametrize("both_fail", [False, True])
def test_r1_limit_critical_evidence_falls_back_without_bypassing_stop(tmp_path, both_fail):
    options, _, _ = limit_setup("sample")
    attempted = []
    def writer(path, record):
        attempted.append(copy.deepcopy(record))
        if record["event"] != "sample" and (both_fail or path.parent == tmp_path):
            raise OSError("critical write failed")
        guard.append_record(path, record)
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB, **options, writer=writer)
    assert result == 1 and calls == [(CID, guard.STOP_TIMEOUT)]
    if both_fail:
        assert len(lines) == 1 and lines[0]["event"] == "sample"
        assert [row["event"] for row in attempted].count("stop_result") == 2
    else:
        assert [row["event"] for row in lines[1:]] == ["critical", "stop_attempt", "stop_result"]
        assert all(row["evidence_location"] == "fallback" for row in lines[1:])
        assert lines[1]["reason"] == "MAX_DURATION_EXPIRED"


def settings_fixture(tmp_path, value):
    appdata = tmp_path / "appdata"
    (appdata / "Docker").mkdir(parents=True)
    settings = appdata / "Docker" / "settings-store.json"
    settings.write_text(value, encoding="utf-8")
    return {"APPDATA": str(appdata), "LOCALAPPDATA": str(tmp_path / "old")}, settings


def test_relocated_settings_never_fall_back_to_old_disk(tmp_path):
    base = tmp_path / "relocated"
    (base / "disk").mkdir(parents=True)
    path = base / "disk" / "docker_data.vhdx"
    path.write_bytes(b"new")
    env, _ = settings_fixture(tmp_path, json.dumps({"CustomWslDistroDir": str(base)}))
    old = Path(env["LOCALAPPDATA"]) / "Docker" / "wsl" / "disk" / "docker_data.vhdx"
    old.parent.mkdir(parents=True)
    old.write_bytes(b"stale")
    assert discover(environ=env) == path
    path.write_bytes(b"")
    with pytest.raises(ValueError):
        discover(environ=env)


@pytest.mark.parametrize("value", ["{", "[]", "{}", '{"CustomWslDistroDir": null}',
                                   '{"CustomWslDistroDir": "relative"}',
                                   '{"CustomWslDistroDir": ["a", "b"]}',
                                   '{"CustomWslDistroDir":"a","CustomWslDistroDir":"b"}'])
def test_invalid_or_ambiguous_settings_fail_closed(tmp_path, value):
    env, _ = settings_fixture(tmp_path, value)
    with pytest.raises((ValueError, OSError)):
        discover(environ=env)


def test_missing_settings_does_not_use_localappdata(tmp_path):
    with pytest.raises((ValueError, OSError)):
        discover(environ={"APPDATA": str(tmp_path), "LOCALAPPDATA": str(tmp_path)})


def test_configured_missing_vhdx_cannot_select_existing_legacy_file(tmp_path):
    base = tmp_path / "relocated"
    (base / "disk").mkdir(parents=True)
    env, _ = settings_fixture(tmp_path, json.dumps({"CustomWslDistroDir": str(base)}))
    old = Path(env["LOCALAPPDATA"]) / "Docker" / "wsl" / "disk" / "docker_data.vhdx"
    old.parent.mkdir(parents=True)
    old.write_bytes(b"stale")
    with pytest.raises(FileNotFoundError):
        discover(environ=env)


def test_settings_must_be_regular_nonempty_file(tmp_path):
    env, settings = settings_fixture(tmp_path, "")
    with pytest.raises(ValueError):
        discover(environ=env)
    with pytest.raises(ValueError):
        guard.checked_host_path(settings.parent)


@pytest.mark.parametrize("name,data", [("disk.vhdx", b""), ("disk.txt", b"nonempty")])
def test_discovery_rejects_zero_or_non_vhdx(tmp_path, name, data):
    path = tmp_path / name
    path.write_bytes(data)
    with pytest.raises(ValueError):
        discover(path)


@pytest.mark.parametrize("path", ["relative.vhdx", "", r"\\server\disk.vhdx",
                                  r"\\?\C:\disk.vhdx"])
def test_discovery_rejects_relative_or_unc(path):
    with pytest.raises(ValueError):
        discover(path)


@pytest.mark.parametrize("kind", [2, 4, 0])
def test_discovery_rejects_nonfixed_volume(tmp_path, kind):
    path = tmp_path / "disk.vhdx"
    path.write_bytes(b"test")
    with pytest.raises(ValueError):
        guard.discover_vhdx(path, volume=lambda p: "root", drive_type=lambda r: kind,
                            identity=lambda r: "guid")


@pytest.mark.parametrize("kind", ["reparse", "symlink"])
def test_discovery_rejects_reparse_ancestor_without_following(tmp_path, monkeypatch, kind):
    original = Path.lstat
    def metadata(path):
        if path == tmp_path:
            return SimpleNamespace(st_mode=0o120777 if kind == "symlink" else 0o040755,
                                   st_file_attributes=0x400 if kind == "reparse" else 0)
        return original(path)
    monkeypatch.setattr(Path, "lstat", metadata)
    with pytest.raises(ValueError, match="reparse"):
        discover(tmp_path / "disk.vhdx")


@pytest.mark.parametrize("section,key,value", [
    ("HostConfig", "Init", None), ("HostConfig", "Init", False),
    ("HostConfig", "Init", 1), ("Config", "StopSignal", None),
    ("Config", "StopSignal", "SIGKILL"), ("Config", "StopSignal", "15"),
    ("Config", "StopTimeout", None), ("Config", "StopTimeout", 1),
    ("Config", "StopTimeout", 10.0), ("Config", "StopTimeout", True),
])
@pytest.mark.parametrize("missing", [False, True])
def test_next19_app_launch_contract_is_explicit(section, key, value, missing):
    items = inspected(APP)
    if missing:
        del items[0][section][key]
    else:
        items[0][section][key] = value
    with pytest.raises(ValueError):
        guard.verified_app(APP, PG, lambda _: items)


def fake_docker(monkeypatch, *, post=None, stop_code=0, inspect_fault=None, elapsed=None):
    calls, clock = [], [0]
    def run(command, **options):
        calls.append((command, options))
        index = len(calls) - 1
        if elapsed is not None:
            clock[0] += elapsed[index]
        if command[1] == "stop":
            return SimpleNamespace(returncode=stop_code)
        if len(calls) == 3:
            if inspect_fault == "timeout":
                raise guard.subprocess.TimeoutExpired(command, options["timeout"])
            if inspect_fault == "failure":
                return SimpleNamespace(returncode=1, stdout="")
            if inspect_fault == "json":
                return SimpleNamespace(returncode=0, stdout="invalid json")
            items = exited() if post is None else post
        else:
            items = inspected(APP)
        return SimpleNamespace(returncode=0, stdout=json.dumps(items))
    monkeypatch.setattr(guard.subprocess, "run", run)
    return calls, clock


def stop_app(**changes):
    return guard.docker_stop(CID, guard.STOP_TIMEOUT, app_container=APP, pg_targets=PG,
                             **{"monotonic": lambda: 0, **changes})


@pytest.mark.parametrize("code", [0, 143])
def test_next19_graceful_stop_requires_exact_id_inspect_and_modern_timeout(monkeypatch, code):
    calls, _ = fake_docker(monkeypatch, post=exited(code))
    assert stop_app() is True
    assert [command for command, _ in calls] == [
        ["docker", "inspect", "--type", "container", CID],
        ["docker", "stop", "--timeout", "10", CID],
        ["docker", "inspect", "--type", "container", CID]]
    assert all(options["timeout"] == 15 and "--time" not in command
               for command, options in calls)


BAD_STATES = [dict(ExitCode=137), dict(OOMKilled=True), dict(Running=True),
              dict(Dead=True), dict(Status="running"), dict(Status="unknown"),
              dict(Error="runtime error"), dict(ExitCode=None), dict(ExitCode=True),
              dict(ExitCode="0"), dict(ExitCode=-1), dict(OOMKilled=None)]


@pytest.mark.parametrize("state", BAD_STATES)
def test_next19_stop_rejects_unsafe_post_state(monkeypatch, state):
    fake_docker(monkeypatch, post=exited(**state))
    assert stop_app() is False


@pytest.mark.parametrize("key", ["Status", "Running", "Dead", "OOMKilled", "Error", "ExitCode"])
def test_next19_missing_post_state_is_unknown(monkeypatch, key):
    post = exited()
    del post[0]["State"][key]
    fake_docker(monkeypatch, post=post)
    assert stop_app() is False


@pytest.mark.parametrize("post", [[], {}, [None], [{"Id": "b" * 64}],
                                  [{"Id": "a" * 12}], [{"Id": CID}], exited() * 2])
def test_next19_post_stop_identity_or_shape_cannot_change(monkeypatch, post):
    fake_docker(monkeypatch, post=post)
    assert stop_app() is False


@pytest.mark.parametrize("fault", ["timeout", "failure", "json"])
def test_next19_post_inspect_failure_is_not_success(monkeypatch, fault):
    fake_docker(monkeypatch, inspect_fault=fault)
    assert stop_app() is False


def test_next19_stop_nonzero_does_not_claim_graceful_success(monkeypatch):
    calls, _ = fake_docker(monkeypatch, stop_code=1)
    assert stop_app() is False
    assert len(calls) == 2


@pytest.mark.parametrize("target", [APP, CID[:12], CID[:63], "*", PG[0], PG[1]])
def test_next19_stop_cannot_target_name_prefix_pg_or_unverified_id(monkeypatch, target):
    calls, _ = fake_docker(monkeypatch)
    assert guard.docker_stop(target, 15, app_container=APP, pg_targets=PG,
                             monotonic=lambda: 0) is False
    assert not any(command[1] == "stop" for command, _ in calls)


@pytest.mark.parametrize("fault", ["replacement", "historical", "pg"])
def test_next19_immutable_id_is_reverified_before_stop(monkeypatch, fault):
    calls, _ = fake_docker(monkeypatch)
    items = inspected(APP)
    if fault in ("replacement", "pg"):
        items[0]["Id"] = "c" * 64 if fault == "replacement" else PG[1]
    if fault == "historical":
        items[0]["Name"] = "/" + guard.APP_PREFIX + "historical"
    assert stop_app(inspect=lambda _: items) is False
    assert not any(command[1] == "stop" for command, _ in calls)


def test_next19_raw_full_id_without_app_verification_never_stops(monkeypatch):
    calls, _ = fake_docker(monkeypatch)
    # A raw ID with no verified App name/PG denylist is never a stop capability.
    assert guard.docker_stop(CID, 15) is False
    assert not any(command[1] == "stop" for command, _ in calls)


@pytest.mark.parametrize("durations,expected", [([2, 10, 1], True), ([2, 10, 3], False),
                                               ([15], False)])
def test_next19_stop_and_inspects_share_one_15_second_budget(monkeypatch, durations, expected):
    calls, clock = fake_docker(monkeypatch, elapsed=durations)
    assert stop_app(monotonic=lambda: clock[0]) is expected
    assert [options["timeout"] for _, options in calls] == [15, 13, 3][:len(calls)]


@pytest.mark.parametrize("state", BAD_STATES)
def test_next19_monitor_retains_failure_evidence_when_stop_claim_is_true(tmp_path, state):
    lookups, calls = [], []
    def inspect(target):
        lookups.append(target)
        return exited(**state) if len(lookups) == 3 else inspected(target)
    def stop(target, timeout):
        calls.append((target, timeout))
        return True
    result, _, lines, _ = run_monitor(tmp_path, guard.CRITICAL_MIN - 1,
                                      inspect=inspect, stop=stop)
    assert result == 1 and calls == [(CID, 15)]
    assert lookups == [APP, CID, CID]
    assert [line["event"] for line in lines] == [
        "sample", "critical", "stop_attempt", "stop_result"]
    for event in lines[-2:]:
        assert event["grace_seconds"] == 10
        assert event["stop_contract"] == {"init": True, "signal": "SIGTERM", "timeout_seconds": 10}
    assert lines[-2]["timeout_seconds"] == 15
    assert lines[-1]["success"] is False


def test_next19_relocated_admission_binds_physical_volumes_and_file(tmp_path, monkeypatch):
    base = tmp_path / "S" / "DockerDesktop"
    (base / "disk").mkdir(parents=True)
    path = base / "disk" / "docker_data.vhdx"
    path.write_bytes(b"synthetic")
    env, _ = settings_fixture(tmp_path, json.dumps({"CustomWslDistroDir": str(base)}))
    monkeypatch.setenv("APPDATA", env["APPDATA"])
    for drive in ("C", "D"):
        (tmp_path / drive).mkdir()
    def volume(path):
        return "VHDX" if "S" in Path(path).parts else (
            "FALLBACK" if "D" in Path(path).parts else "RUN")
    now = dt.datetime(2026, 11, 24, tzinfo=dt.timezone.utc)
    record = guard.preflight(tmp_path / "C", fallback_dir=tmp_path / "D", volume=volume,
                             drive_type=lambda _: 3, identity=guid,
                             disk_usage=usage(30 * guard.GIB),
                             now=lambda: now, checked_at=lambda: now)
    assert record["status"] == "passed" and record["vhdx_path"] == str(path.resolve())
    assert record["observed_at_utc"] == now.isoformat()
    assert record["vhdx_file_identity"] == guard.file_metadata(path)
    assert record["vhdx_volume"] == dict(root="VHDX", identity=guid("VHDX").casefold(),
                                       drive_type=3, total_bytes=1000 * guard.GIB,
                                       free_bytes=30 * guard.GIB)
    assert record["minimum_free_bytes"] == 20 * guard.GIB
    assert len({record[role]["identity"] for role in (
        "vhdx_volume", "primary_log_volume", "fallback_log_volume")}) == 3


@pytest.mark.parametrize("field", ["st_dev", "st_ino", "st_mtime_ns", "st_size"])
@pytest.mark.parametrize("value", [None, 0, -1, True, "unknown"])
def test_next19_missing_or_malformed_file_identity_fails_closed(tmp_path, field, value):
    metadata = stat()(None)
    setattr(metadata, field, value)
    assert preflight(tmp_path, stat=lambda _: metadata)["status"] == "failed"


@pytest.mark.parametrize("field", ["st_dev", "st_ino", "st_mtime_ns", "st_size"])
def test_next19_file_identity_drift_during_sample_fails_closed(tmp_path, field):
    reads = [0]
    def metadata(_):
        value = stat()(None)
        reads[0] += 1
        if reads[0] > 1:
            setattr(value, field, getattr(value, field) + 1)
        return value
    assert preflight(tmp_path, stat=metadata)["status"] == "failed"


@pytest.mark.parametrize("age", [-1, 6])
def test_next19_stale_or_future_timestamp_rejected(tmp_path, age):
    now = dt.datetime(2026, 11, 24, tzinfo=dt.timezone.utc)
    assert preflight(tmp_path, now=lambda: now - dt.timedelta(seconds=age),
                     checked_at=lambda: now)["status"] == "failed"


@pytest.mark.parametrize("clock", [None, "unknown", dt.datetime(2026, 11, 24)])
def test_next19_unknown_or_naive_timestamp_rejected(tmp_path, clock):
    assert preflight(tmp_path, now=lambda: clock)["status"] == "failed"


@pytest.mark.parametrize("total,free", [(0, 0), (-1, 0), (100, 101), (100, -1),
                                       (True, 0), (100, True), (None, 0), (100, None)])
def test_next19_physical_host_metrics_must_be_well_formed(tmp_path, total, free):
    def disk(root):
        return SimpleNamespace(total=total, free=free) if root == "VHDX" else usage(30 * guard.GIB)(
            root)
    assert preflight(tmp_path, disk_usage=disk)["status"] == "failed"


def test_next19_invalid_volume_guid_cannot_admit(tmp_path):
    with pytest.raises(ValueError):
        preflight(tmp_path, identity=lambda _: "caller-supplied-volume")


def test_next19_settings_identity_cannot_drift_during_read(tmp_path, monkeypatch):
    env, _ = settings_fixture(tmp_path, "{}")
    count = [0]
    original = guard.file_metadata
    def metadata(path, *args):
        value = original(path, *args)
        count[0] += 1
        value["inode"] += count[0]
        return value
    monkeypatch.setattr(guard, "file_metadata", metadata)
    with pytest.raises(ValueError, match="settings changed"):
        discover(environ=env)


def test_next19_late_layout_observation_cannot_admit_stale_sample(tmp_path):
    now = dt.datetime(2026, 11, 24, tzinfo=dt.timezone.utc)
    checks = iter([now, now + dt.timedelta(seconds=6)])
    assert preflight(tmp_path, now=lambda: now, checked_at=lambda: next(checks))[
        "status"] == "failed"


def test_next19_volume_identity_cannot_drift_between_layout_and_sample(tmp_path):
    reads = [0]
    def identity(root):
        if root == "VHDX":
            reads[0] += 1
        return guid("fixed") if root == "VHDX" and reads[0] in (3, 4) else guid(root)
    assert preflight(tmp_path, identity=identity)["status"] == "failed"


@pytest.mark.parametrize("field", ["st_dev", "st_ino", "st_mtime_ns"])
def test_next19_absent_file_identity_cannot_admit(tmp_path, field):
    metadata = stat()(None)
    delattr(metadata, field)
    assert preflight(tmp_path, stat=lambda _: metadata)["status"] == "failed"


def test_next19_caller_passed_flag_is_not_host_evidence(tmp_path):
    assert preflight(tmp_path, passed=True)["status"] == "failed"


@pytest.mark.parametrize("interval", [1, 4, 6, 10])
def test_next19_monitor_cadence_cannot_change(tmp_path, interval):
    with pytest.raises(ValueError, match="monitor parameters"):
        run_monitor(tmp_path, 30 * guard.GIB, interval=interval)


def test_next19_thresholds_remain_unchanged():
    assert (guard.PREFLIGHT_MIN, guard.CRITICAL_MIN, guard.LOG_MIN) == (
        20 * guard.GIB, 10 * guard.GIB, guard.GIB)
    assert guard.STOP_TIMEOUT == 15 and guard.STOP_CONTRACT == {
        "init": True, "signal": "SIGTERM", "timeout_seconds": 10}


@pytest.mark.parametrize("field,value", [("st_dev", 9), ("st_ino", 9), ("st_size", 100),
                                        ("st_mtime_ns", 2)])
def test_next19_monitor_rejects_replacement_or_regression_between_samples(tmp_path, field, value):
    reads = [0]
    def metadata(_):
        result = stat()(None)
        reads[0] += 1
        if reads[0] > 2:
            setattr(result, field, value)
        return result
    result, calls, lines, _ = run_monitor(tmp_path, 30 * guard.GIB, stat=metadata)
    assert result == 1 and calls == [(CID, 15)]
    assert [line["event"] for line in lines] == [
        "sample", "critical", "stop_attempt", "stop_result"]
    assert lines[1]["reason"] == "VHDX_IDENTITY_CHANGED"
