"""FACTOR-02 safety/measurement failures without a DB, Docker or business imports."""

import ast
import json
from pathlib import Path
from threading import Thread
from types import SimpleNamespace

import pytest

from scripts import factor02_measurement as m
from scripts import factor02_supervisor as s


def monitor_with_arm_timing(config, evidence, fallback, output):
    """Prepare the host's fixed arm clock; the production monitor never starts it."""
    wave = json.loads((Path(evidence)/"wave.json").read_text(encoding="utf-8"))
    duration = (1800, 2700, 4500)[(config["arm_index"]-1)//3]
    config.update(arm_started_monotonic=wave["started_monotonic"],
                  arm_deadline_monotonic=wave["started_monotonic"]+duration,
                  hard_deadline_epoch=wave["started_epoch"]+duration-1)
    return s.monitor(config, evidence, fallback, output)


def options(**changes):
    return SimpleNamespace(**(dict(optimized=False, biz03_once=False, profile=False,
        candidate_diagnostics=False, phase_file=None, implementation_sha=m.BASE,
        stocks=10, months=1, arm="baseline", run_id="00000000-0000-0000-0000-000000000001",
        supervisor_lease=Path("lease.json")) | changes))


def test_baseline_forces_every_optional_flag_off_and_legacy_file_is_untouched():
    env = {key.upper(): "true" for key in m.FLAGS}
    assert not any(m.configure(options(), env).values())
    assert set(env.values()) == {"false"}
    source = Path("scripts/business_recalc_measure.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    assert any(isinstance(n, ast.If) and ast.unparse(n.test) == "plan_input and (not channel)"
               for n in ast.walk(tree))  # Exact old branch stays available to old tests.
    assert "if measure:" in source and "F02_PLAN_FORBIDDEN" in source


@pytest.mark.parametrize("output,expected", [
    ("PID RSS\n1 12\n", 12*1024),
    ("PID RSS\n1 12\n25 3\n", 15*1024),
    (" \tPID\tRSS \r\n 1\t12 \r\n 25 0\r\n ", 12*1024),
])
def test_rss_pid_table_preserves_current_process_sum_in_bytes(output, expected):
    assert s.parse_app_rss(output) == expected


@pytest.mark.parametrize("output", [
    "", " \n", "PID RSS\n", "RSS\n12", "PID VSZ\n1 12", "RSS PID\n12 1",
    "PID RSS KiB\n1 12 KiB", "PID RSS\n1 unknown", "PID RSS\n1 -1",
    "PID RSS\n1 1.5", "PID RSS\n1 12KiB", "PID RSS\n1", "PID RSS\n1 12 13",
    "PID RSS\n0 12", "PID RSS\n-1 12", "PID RSS\n1.5 12", "PID RSS\none 12",
    "PID RSS\n1 12\n1 15", "PID RSS\n01 12", "PID RSS\n1 0\n2 0",
    "PID RSS\n1 12\n\n2 15", "PID RSS\n1 １２", "PID RSS\n１ 12",
    "PID RSS\n1 +12", "PID RSS\n1 1e3", "PID RSS\n1 12\x00", None,
])
def test_rss_pid_table_rejects_missing_ambiguous_or_invalid_metrics(output):
    with pytest.raises(ValueError, match="^F02_APP_RSS$"):
        s.parse_app_rss(output)


def test_rss_sampling_uses_one_verified_command_and_original_shared_deadline(monkeypatch):
    calls = []
    monkeypatch.setattr(s, "time", SimpleNamespace(monotonic=lambda: 9.))
    def run(command, **kwargs):
        calls.append((command, kwargs["timeout"]))
        return SimpleNamespace(returncode=0, stdout=b"PID RSS\n10 4\n11 6\n")
    monkeypatch.setattr(s.subprocess, "run", run)
    token = s.DOCKER_DEADLINE.set(10.)
    try:
        assert s.sample_app_rss("synthetic-app") == 10*1024
        assert calls == [(["docker", "top", "synthetic-app", "-o", "pid,rss"], 1.)]
        monkeypatch.setattr(s, "time", SimpleNamespace(monotonic=lambda: 10.))
        with pytest.raises(ValueError, match="^F02_DEADLINE$"):
            s.sample_app_rss("synthetic-app")
        assert len(calls) == 1
    finally:
        s.DOCKER_DEADLINE.reset(token)


@pytest.mark.parametrize("failure", ["nonzero", "timeout", "malformed"])
def test_rss_failure_is_not_retried_or_replaced_with_another_memory_metric(monkeypatch, failure):
    import subprocess

    calls = []
    def run(command, **kwargs):
        calls.append(command)
        assert kwargs["timeout"] <= 5
        if failure == "timeout":
            raise subprocess.TimeoutExpired("private-argv", 5, stderr=b"synthetic-private")
        return SimpleNamespace(returncode=1 if failure == "nonzero" else 0,
                               stdout=b"RSS\n123", stderr=b"synthetic-private")
    monkeypatch.setattr(s.subprocess, "run", run)
    with pytest.raises((ValueError, subprocess.TimeoutExpired)) as caught:
        s.sample_app_rss("synthetic-app")
    assert len(calls) == 1
    assert calls[0] == ["docker", "top", "synthetic-app", "-o", "pid,rss"]
    assert "synthetic-private" not in json.dumps(s.safe_failure(caught.value))


@pytest.mark.parametrize("operation,stderr,expected", [
    (("top", "app", "-o", "pid,rss"),
     b"Error response from daemon: Couldn't find PID field in ps output\n", "TOP_INVALID_FORMAT"),
    (("top", "app", "-eo", "rss"),
     b"Error response from daemon: Couldn't find PID field in ps output\n", "TOP_INVALID_FORMAT"),
    (("top", "app", "-o", "pid,rss"), b"invalid format of unrelated service", "OTHER"),
    (("top", "app", "-o", "pid,rss"), b"other: Couldn't find PID field in ps output", "OTHER"),
    (("exec", "app", "psql"),
     b"Error response from daemon: Couldn't find PID field in ps output\n", "OTHER"),
])
def test_rss_diagnostic_uses_only_confirmed_operation_specific_error(monkeypatch, operation,
                                                                  stderr, expected):
    private = b"synthetic-rss-private-credential"
    payload = stderr+b"\n"+private
    monkeypatch.setattr(s.subprocess, "run", lambda *a, **k:
        SimpleNamespace(returncode=1, stdout=private, stderr=payload))
    targets = s.DOCKER_TARGETS.set({"APP": "app"})
    stage = s.ADMISSION_STAGE.set("CONTAINER_RESOURCES")
    try:
        with pytest.raises(ValueError, match="^F02_DOCKER_UNAVAILABLE$") as caught:
            s.docker(*operation)
        diagnostic = s.safe_failure(caught.value)["docker_failure"]
        assert diagnostic["stderr_class"] == expected
        expected_operation = "top_rss" if operation[0] == "top" else "exec_psql"
        assert diagnostic["docker_operation"] == expected_operation
        assert diagnostic["target_role"] == "APP"
        assert diagnostic["failure_stage"] == "CONTAINER_RESOURCES"
        assert diagnostic["stderr_bytes"] == len(payload)
        assert diagnostic["stdout_bytes"] == len(private)
        assert private.decode() not in json.dumps(diagnostic)
        assert stderr.decode() not in json.dumps(diagnostic)
        assert s.safe_docker_diagnostic(diagnostic) == diagnostic
    finally:
        s.DOCKER_TARGETS.reset(targets)
        s.ADMISSION_STAGE.reset(stage)


@pytest.mark.parametrize("value,expected", [
    (None, "F02_RESOURCE_NOT_MEASURED"), (0, "F02_RESOURCE_NOT_MEASURED"),
    (-1, "F02_RESOURCE_INVALID"), (float("nan"), "F02_RESOURCE_INVALID"),
    (float("inf"), "F02_RESOURCE_INVALID"), ("123", "F02_RESOURCE_INVALID"),
    (True, "F02_RESOURCE_INVALID"), (2.75*m.GIB, "F02_APP_MEMORY"),
    (2.75*m.GIB+1, "F02_APP_MEMORY"),
])
def test_rss_resource_guard_still_requires_fresh_positive_bounded_numeric_metric(value, expected):
    with pytest.raises(ValueError, match="^"+expected+"$"):
        guard().check(sample() | {"app_rss": value}, now=0)


def test_rss_guard_accepts_only_below_limit_and_never_uses_missing_or_stale_rss():
    guard().check(sample() | {"app_rss": 2.75*m.GIB-1}, now=0)
    missing = sample()
    del missing["app_rss"]
    with pytest.raises(ValueError, match="^F02_RESOURCE_NOT_MEASURED$"):
        guard().check(missing, now=0)
    with pytest.raises(ValueError, match="^F02_SAMPLE_STALE$"):
        guard().check(sample(), now=10.001)


@pytest.fixture
def rss_live_observer(monkeypatch, tmp_path):
    config = dict(run_id="00000000-0000-0000-0000-000000000001",
        wave_id="00000000-0000-0000-0000-000000000002", harness_sha="a"*40,
        output_name="arm-1.json", app_id="b"*64, pg_id="c"*64, vhdx="synthetic.vhdx")
    observer = s.LiveObservation(config, tmp_path, tmp_path)
    observer.pg_identity_checked = True
    state = {"State": {"Running": True, "OOMKilled": False}}
    monkeypatch.setattr(observer, "inspected", lambda: (state, state))
    monkeypatch.setattr(s, "host_preflight", lambda *a, **k: sample())
    calls = []
    def run(command, **kwargs):
        calls.append(command)
        if command[1] == "stats":
            output = "\n".join(json.dumps(dict(ID=config[key], MemUsage="1MiB / 4GiB",
                                               CPUPerc="0.01%")) for key in ("app_id", "pg_id"))
        elif command[1] == "top":
            assert command == ["docker", "top", config["app_id"], "-o", "pid,rss"]
            output = "PID RSS\n100 20\n101 30\n"
        elif command[3] == "cat":
            output = "1048576\n2097152\nusage_usec 123\noom 0\noom_kill 0"
        else:
            assert command[3] == "df"
            output = "Avail\n"+str(20*m.GIB)
        return SimpleNamespace(returncode=0, stdout=output.encode(), stderr=b"")
    monkeypatch.setattr(s.subprocess, "run", run)
    return observer, config, calls, run


def test_real_collect_uses_rss_parser_instead_of_cgroup_or_docker_memory(rss_live_observer):
    observer, config, calls, _ = rss_live_observer
    value = observer.collect()
    assert value["app_rss"] == 50*1024
    assert value["app_rss"] != value["app_bytes"] == value["app_docker_cli_bytes"]
    assert [c[1] for c in calls] == ["stats", "exec", "exec", "top", "exec", "exec"]
    assert calls[3][2] == config["app_id"]


@pytest.mark.parametrize("database_oid", [123, 124])
def test_real_collect_preserves_numeric_oid_and_rejects_replaced_database(
        rss_live_observer, monkeypatch, tmp_path, database_oid):
    observer, config, _, _ = rss_live_observer
    name = "f02_"+"a"*32+"_test"
    (tmp_path/"arm-1.db-intent.json").write_text(json.dumps(dict(
        run_id=config["run_id"], database=name)), encoding="utf-8")
    (tmp_path/"arm-1.db-created.json").write_text(json.dumps(dict(
        run_id=config["run_id"], database=name, oid=123, owner="factor02_owner")),
        encoding="utf-8")

    def query(sql, database):
        assert database == name
        # Exact PG17 JSON behavior confirmed by the real isolated Smoke: OID is
        # a JSON string unless explicitly converted to a supported numeric type.
        return json.dumps(dict(bytes=100, oid=database_oid if "oid::bigint" in sql
                               else str(database_oid), owner="factor02_owner"))
    monkeypatch.setattr(observer, "query", query)
    if database_oid == 123:
        assert observer.collect()["db_bytes"] == 100
    else:
        with pytest.raises(ValueError, match="^F02_DATABASE_IDENTITY$"):
            observer.collect()


def test_real_rss_initial_failure_revokes_lease_closes_wave_and_cannot_reuse_old_value(
        rss_live_observer, monkeypatch, tmp_path):
    observer, config, calls, original_run = rss_live_observer
    s.open_wave(tmp_path, sample())
    config.update(arm_index=1, scale="Smoke")
    def run(command, **kwargs):
        if command[1] == "top":
            calls.append(command)
            return SimpleNamespace(returncode=1, stdout=b"", stderr=b"synthetic-private")
        return original_run(command, **kwargs)
    monkeypatch.setattr(s.subprocess, "run", run)
    monkeypatch.setattr(s, "LiveObservation", lambda *a: observer)
    monkeypatch.setattr(s, "verify_wave_inventory", lambda *a: None)
    result = monitor_with_arm_timing(config, tmp_path, tmp_path, tmp_path/"supervisor-1.json")
    assert result["status"] == "UNCONFIRMED" and result["cleanup"] == "RETAINED"
    assert result["failure_stage"] == "CONTAINER_RESOURCES"
    assert result["docker_failure"]["docker_operation"] == "top_rss"
    assert result["docker_failure"]["target_role"] == "APP"
    assert sum(c[1] == "top" for c in calls) == 1
    assert json.loads((tmp_path/"lease.json").read_text())["state"] == "REVOKED"
    assert (tmp_path/"wave.blocked.json").is_file()
    assert not list(tmp_path.glob("sample-*.json"))
    assert "synthetic-private" not in json.dumps(result)


@pytest.mark.parametrize("field", ["optimized", "biz03_once", "profile", "candidate_diagnostics",
                                   "phase_file"])
def test_modes_are_mutually_exclusive(field):
    with pytest.raises(ValueError, match="F02_CONFLICTING_MODE"):
        m.configure(options(**{field: True}), {})


@pytest.mark.parametrize("arm,expected", [("baseline", ()), ("input-reuse", (m.FLAGS[0],)),
    ("raw-preflight", (m.FLAGS[1],)), ("cpu", (m.FLAGS[2],))])
def test_each_single_arm_has_exactly_its_own_flag_and_cannot_run_unauthorized(arm, expected):
    assert m.ARMS[arm] == expected
    if arm != "baseline":
        with pytest.raises(ValueError, match="F02_COMPARISON_NOT_AUTHORIZED"):
            m.configure(options(arm=arm), {})


@pytest.mark.parametrize("sql,compiled,stage,expected", [
    ("WITH q AS (SELECT 1) INSERT INTO t SELECT * FROM q", None, "query", "OTHER"),
    ("WITH q AS (DELETE FROM t RETURNING *) SELECT * FROM q", None, "query", "OTHER"),
    ("WITH q AS (...) INSERT INTO t ...", SimpleNamespace(is_insert=True), "query", "INSERT"),
    ("WITH input_keys AS (SELECT ...) SELECT ...", None, "candidate.lookup", "SELECT"),
    ("SELECT 1", None, "x", "SELECT"), ("LOCK TABLE t IN SHARE MODE", None, "x", "LOCK"),
    ("SET LOCAL lock_timeout='1s'", None, "x", "CONTROL"),
    ("", None, "x", "OTHER"),
])
def test_sql_classification_never_guesses_with(sql, compiled, stage, expected):
    context = SimpleNamespace(compiled=SimpleNamespace(statement=compiled))
    assert m.sql_kind(sql, context, stage) == expected


def attempt(evidence, *, fail=False):
    context = SimpleNamespace(compiled=None)
    evidence.before(None, None, "SELECT 1", None, context, False)
    evidence.end(context, failed=fail)


def test_real_root_boundary_keeps_worker_finally_and_excludes_verification():
    ticks = iter(range(100))
    evidence = m.Evidence(clock=lambda: next(ticks))
    attempt(evidence)  # Seed is outside root.
    evidence.begin_root()
    with evidence.phase("business", "worker.execute"):
        attempt(evidence)
        with evidence.phase("business", "worker.cleanup"):
            attempt(evidence, fail=True)
    frozen = evidence.freeze_root()
    attempt(evidence)  # Independent verification cannot mutate the root snapshot.
    assert evidence.root_snapshot == frozen
    assert frozen["sql_attempts"] == {"SELECT": 2}
    assert sum(v["failures"] for v in frozen["sql"].values()) == 1
    assert {v["stage"] for v in frozen["intervals"]} == {"worker.execute", "worker.cleanup"}
    assert frozen["server_execution_seconds"] == "NOT_MEASURED"
    assert frozen["wire_bytes"] == "NOT_MEASURED"


def test_inflight_query_cannot_freeze_and_failed_query_attempt_is_retained():
    evidence = m.Evidence()
    evidence.begin_root()
    context = SimpleNamespace(compiled=None)
    evidence.before(None, None, "SELECT 1", None, context, False)
    with pytest.raises(ValueError, match="F02_SQL_IN_FLIGHT"):
        evidence.freeze_root()
    evidence.failed(SimpleNamespace(execution_context=context))
    assert evidence.freeze_root()["sql_attempts"] == {"SELECT": 1}


def test_concurrent_heartbeat_does_not_inherit_business_context():
    evidence = m.Evidence()
    evidence.begin_root()
    with m.area("business", "engine.factors"):
        thread = Thread(target=attempt, args=(evidence,))
        thread.start()
        thread.join()
        attempt(evidence)
    result = evidence.freeze_root()
    assert ("heartbeat_control", "independent_thread", "SELECT") in result["sql"]
    assert ("business", "engine.factors", "SELECT") in result["sql"]


def test_output_is_exclusive_and_has_no_nan(tmp_path):
    target = tmp_path / "result.json"
    m.write_new(target, {"status": "INCOMPLETE"})
    with pytest.raises(FileExistsError):
        m.write_new(target, {"status": "SUCCESS"})
    assert json.loads(target.read_text())["status"] == "INCOMPLETE"
    with pytest.raises(ValueError):
        m.write_new(tmp_path / "nan.json", {"cpu": float("nan")})


def valid_cleanup():
    intent = dict(database="f02_"+"b"*32+"_test", oid=99, owner="synthetic_owner",
                  marker="synthetic-marker", system_identifier="synthetic-system", run_id="run")
    result = dict(run_id="run", status="COMPLETE", commit="CONFIRMED", app_id="a"*64)
    execution = dict(app_id="a"*64, run_id="run", container_exited=True, exit_code=0,
                     private_pid_namespace=True, no_escape_mounts=True,
                     runtime_scope_closed=True, supervisor_healthy=True)
    facts = dict(name=intent["database"], oid=99, owner=intent["owner"], marker=intent["marker"],
                 system_identifier=intent["system_identifier"], sessions=0,
                 prepared_transactions=0, job_status="SUCCESS", publication="PUBLISHED")
    return intent, result, execution, facts


@pytest.mark.parametrize("field,value", [("oid", 100), ("owner", "other"), ("name", "other_test"),
    ("marker", "wrong"), ("system_identifier", "wrong"), ("sessions", 1),
    ("prepared_transactions", 1), ("job_status", "RUNNING"), ("publication", "PREPARING")])
def test_wrong_db_or_unknown_transaction_is_retained(field, value):
    intent, result, execution, facts = valid_cleanup()
    facts[field] = value
    deleted = []
    with pytest.raises(ValueError):
        s.cleanup_after_exit(intent, result, execution, facts, lambda *a: deleted.append(a))
    assert deleted == []


@pytest.mark.parametrize("key,value", [("container_exited", False), ("exit_code", 86),
    ("private_pid_namespace", False), ("no_escape_mounts", False), ("runtime_scope_closed", False),
    ("supervisor_healthy", False), ("app_id", "f"*64)])
def test_child_return_or_empty_connection_list_does_not_prove_exit(key, value):
    intent, result, execution, facts = valid_cleanup()
    execution[key] = value
    with pytest.raises(ValueError, match="F02_EXECUTOR_UNCONFIRMED"):
        m.cleanup_permitted(intent, result, execution, facts)


def test_success_cleanup_exact_owned_identity_and_unknown_drop_not_retried():
    values = valid_cleanup()
    calls = []
    def drop(*args):
        calls.append(args)
        raise ConnectionError("synthetic lost ACK")
    with pytest.raises(ConnectionError):
        s.cleanup_after_exit(*values, drop)
    assert calls == [(values[0]["database"], 99, "synthetic_owner")]


def sample():
    return dict(sampled=0, host_free=50*m.GIB, host_ram_free=12*m.GIB,
        docker_ram=10*m.GIB, docker_cpus=4, logical=10*m.GIB, allocated=5*m.GIB,
        identity={"volume": "volume1", "device": 1, "inode": 2},
        app_bytes=m.GIB, app_rss=m.GIB, pg_bytes=m.GIB,
        app_oom=False, pg_oom=False, pg_fs_free=20*m.GIB, evidence_free=20*m.GIB,
        fallback_free=2*m.GIB, runner_alive=True, supervisor_alive=True, db_bytes=100,
        evidence_bytes=100, output_writable=True, app_memory_peak=m.GIB,
        pg_memory_peak=m.GIB, app_cpu_usec=100, pg_cpu_usec=100)


def guard():
    return m.ResourceGuard("Smoke", sample(), wave_started=0, arm_started=0,
                           wave_growth_start=sample())


@pytest.mark.parametrize("changes,now,reason", [
    ({"host_free": m.GIB}, 0, "F02_HOST_DISK"),
    ({"allocated": None}, 0, "F02_RESOURCE_NOT_MEASURED"),
    ({"logical": 11*m.GIB}, 0, "F02_ARM_DISK_GROWTH"),
    ({"identity": {"volume": "other"}}, 0, "F02_VHDX_IDENTITY"),
    ({"db_bytes": m.GIB}, 0, "F02_DATABASE_GROWTH"),
    ({"host_ram_free": m.GIB}, 0, "F02_HOST_RAM"),
    ({"app_oom": True}, 0, "F02_OOM"), ({"pg_oom": True}, 0, "F02_OOM"),
    ({}, 11, "F02_SAMPLE_STALE"),
    ({"runner_alive": False}, 0, "F02_RUNNER_LOST"),
    ({"supervisor_alive": False}, 0, "F02_SUPERVISOR_LOST"),
    ({"cancel_requested": True}, 0, "F02_USER_CANCEL"),
    ({"output_writable": False}, 0, "F02_OUTPUT_FAILED"),
    ({"sampled": 900, "root_started": 0}, 900, "F02_ROOT_TIMEOUT"),
    ({"app_rss": 2.75*m.GIB}, 0, "F02_APP_MEMORY"),
    ({"pg_bytes": 2.7*m.GIB}, 0, "F02_PG_MEMORY"),
])
def test_resource_failures_stop_without_unknown_metrics_becoming_zero(changes, now, reason):
    value = sample() | changes
    with pytest.raises(ValueError, match=reason):
        guard().check(value, now=now)


def test_two_consecutive_five_second_samples_define_sustained_app_memory_limit():
    value = sample() | {"app_bytes": 3.6*m.GIB}
    resource = guard()
    resource.check(value, now=0)
    value["sampled"] = 5
    with pytest.raises(ValueError, match="F02_APP_MEMORY"):
        resource.check(value, now=5)


def test_stop_deadline_cannot_be_extended_and_drop_is_never_part_of_failure():
    ticks = [1799]
    resource = guard()
    calls = []
    result = s.observe_loop(resource, lambda: sample(), lambda x: calls.append("emit"),
        lambda reason: calls.append("cancel"), lambda reason: calls.append("stop"),
        clock=lambda: ticks[0], sleep=lambda seconds: ticks.__setitem__(0, ticks[0]+seconds))
    assert ticks[0] <= 1800
    assert result["status"] == "UNCONFIRMED" and result["cleanup"] == "RETAINED"
    assert calls == ["cancel", "stop"]


def test_database_lifecycle_contains_no_child_drop_and_preserves_all_fixed_files():
    source = Path("scripts/factor02_measurement.py").read_text(encoding="utf-8")
    function = next(n for n in ast.parse(source).body
                    if isinstance(n, ast.FunctionDef) and n.name == "owned_database")
    assert "DROP DATABASE" not in ast.unparse(function)
    assert "finally" in ast.unparse(function) and "engine.dispose()" in ast.unparse(function)
    import hashlib
    import subprocess

    # Historical v4 manifest remains verified against its frozen commit.
    v4 = json.loads(Path("docs/acceptance/r1_current_business_sources_v4.json").read_text())
    for relative, digest in v4["sources"].items():
        raw = subprocess.check_output(
            ["git", "show", f"92a45c99eb0c916daa91b62db558cc5a32100dde:{relative}"], timeout=5
        ).replace(b"\r\n", b"\n")
        assert hashlib.sha256(raw).hexdigest() == digest
    # Historical v5 manifest remains verified against its frozen commit.
    v5 = json.loads(Path("docs/acceptance/r1_current_business_sources_v5.json").read_text())
    for relative, digest in v5["sources"].items():
        raw = subprocess.check_output(
            ["git", "show", f"7319e51846df118a07aa84959bb409d3c81637e4:{relative}"], timeout=5
        ).replace(b"\r\n", b"\n")
        assert hashlib.sha256(raw).hexdigest() == digest
    # Historical v6 manifest remains verified against its frozen commit.
    v6 = json.loads(Path("docs/acceptance/r1_current_business_sources_v6.json").read_text())
    for relative, digest in v6["sources"].items():
        raw = subprocess.check_output(
            ["git", "show", f"d93d2250c04c954d337e4f5c15f94b3a07f7d720:{relative}"], timeout=5
        ).replace(b"\r\n", b"\n")
        assert hashlib.sha256(raw).hexdigest() == digest
    # Historical v7 manifest remains verified against its frozen commit.
    v7 = json.loads(Path("docs/acceptance/r1_current_business_sources_v7.json").read_text())
    for relative, digest in v7["sources"].items():
        raw = subprocess.check_output(
            ["git", "show", f"b36fd8d8a806f97d3d028ec5ea77958fd996ca4d:{relative}"], timeout=5
        ).replace(b"\r\n", b"\n")
        assert hashlib.sha256(raw).hexdigest() == digest
    # Historical v8 manifest remains verified against its frozen commit.
    v8 = json.loads(Path("docs/acceptance/r1_current_business_sources_v8.json").read_text())
    for relative, digest in v8["sources"].items():
        raw = subprocess.check_output(
            ["git", "show", f"c8fdb750a99780d1658ac98bbc9758fd3109bfb6:{relative}"], timeout=5
        ).replace(b"\r\n", b"\n")
        assert hashlib.sha256(raw).hexdigest() == digest
    # Historical v9 manifest remains verified against its frozen commit.
    v9 = json.loads(Path("docs/acceptance/r1_current_business_sources_v9.json").read_text())
    for relative, digest in v9["sources"].items():
        raw = subprocess.check_output(
            ["git", "show", f"9d23e1f70706954d67872c983ac33526ce97d8cf:{relative}"], timeout=5
        ).replace(b"\r\n", b"\n")
        assert hashlib.sha256(raw).hexdigest() == digest
    # Historical v10 manifest remains verified against its frozen commit.
    v10 = json.loads(Path("docs/acceptance/r1_current_business_sources_v10.json").read_text())
    for relative, digest in v10["sources"].items():
        raw = subprocess.check_output(
            ["git", "show", f"92926e53159133833a11f6cd907c2d993b9dc226:{relative}"], timeout=5
        ).replace(b"\r\n", b"\n")
        assert hashlib.sha256(raw).hexdigest() == digest
    # Historical v11 sources stay pinned against their committed revision.
    v11 = json.loads(Path("docs/acceptance/r1_current_business_sources_v11.json").read_text())
    for relative, digest in v11["sources"].items():
        raw = subprocess.check_output(
            ["git", "show", f"16f04394b99b13b95eb692aac2c47475ddaa4884:{relative}"], timeout=5
        ).replace(b"\r\n", b"\n")
        assert hashlib.sha256(raw).hexdigest() == digest
    # Current business sources are verified against the v12 continuation manifest.
    v12 = json.loads(Path("docs/acceptance/r1_current_business_sources_v12.json").read_text())
    for relative, digest in v12["sources"].items():
        raw = Path(relative).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(raw).hexdigest() == digest


def test_expired_or_mismatched_supervisor_cannot_authorize_even_a_connection(tmp_path):
    from scripts.factor02_runtime_contract import TrustedIdentity

    lease = tmp_path / "lease.json"
    data = dict(run_id="run", state="ADMITTED", observed_epoch=100, business_sha=m.BASE,
                harness_sha="a"*40, app_id="b"*64, pg_id="c"*64)
    m.write_new(lease, data)
    # Explicit offline expectation; formal main obtains this from a verified RO mount.
    data.update(wave_id="wave", app_image="app", pg_image="pg", policy_sha256="policy",
                execution_config_sha256="config", marker="marker", system_identifier="123",
                hard_deadline_epoch=200)
    lease.write_text(json.dumps(data), encoding="utf-8")
    expected = TrustedIdentity(tuple((k, v) for k, v in data.items()
                                    if k not in {"state", "observed_epoch"}))
    assert m.verify_lease(lease, "run", expected=expected, now=lambda: 105) == data
    for run_id, instant in (("other", 105), ("run", 111)):
        with pytest.raises(ValueError):
            m.verify_lease(lease, run_id, expected=expected, now=lambda instant=instant: instant)


def test_preflight_docker_failure_never_creates_resources(monkeypatch, tmp_path, capsys):
    def unavailable(*args):
        raise ValueError("F02_DOCKER_UNAVAILABLE")
    monkeypatch.setattr(s, "docker", unavailable)
    monkeypatch.setattr("sys.argv", ["preflight", "--preflight", "--evidence", str(tmp_path),
        "--fallback", str(tmp_path), "--output", str(tmp_path/"preflight.json")])
    assert s.main() == 2
    result = json.loads((tmp_path/"preflight.json").read_text())
    assert result["resources_created"] == result["root_attempts"] == 0
    assert result["wave_started"] is False
    assert "DSN" not in capsys.readouterr().out


@pytest.mark.parametrize("version,marker,physical,code", [
    ("160000", "00000000-0000-0000-0000-000000000001", "123", "MARKER_MISMATCH"),
    ("170000", "wrong", "123", "MARKER_MISMATCH"),
    ("170000", "00000000-0000-0000-0000-000000000001", "wrong", "ID_MISMATCH"),
])
def test_reused_physical_verifier_fails_before_any_resource_creation(
        monkeypatch, version, marker, physical, code):
    from scripts import v14_test_database
    from scripts.v14_test_database import verified_test_url

    monkeypatch.setenv("TEST_DATABASE_URL", "postgresql+psycopg://127.0.0.1/factor02_control_test")
    monkeypatch.setenv("V14_TEST_INSTANCE", "00000000-0000-0000-0000-000000000001")
    monkeypatch.setenv("V14_TEST_SYSTEM_IDENTIFIER", "123")
    calls = []
    class Connection:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass
        def scalar(self, statement):
            calls.append(str(statement))
            return version if "server_version_num" in str(statement) else physical \
                if "system_identifier" in str(statement) else marker
    monkeypatch.setattr(v14_test_database, "create_engine", lambda *a, **k:
        SimpleNamespace(connect=Connection, dispose=lambda: None))
    with pytest.raises(RuntimeError, match=code):
        verified_test_url()
    assert not any("CREATE" in sql or "DROP" in sql for sql in calls)


def test_lost_create_ack_retains_intent_and_never_drops(monkeypatch, tmp_path):
    import sqlalchemy
    from sqlalchemy.engine import make_url

    from scripts import v14_test_database

    args = options(supervisor_lease=tmp_path/"lease.json")
    args.output = tmp_path/"result.json"
    from scripts.factor02_runtime_contract import BINDINGS, TrustedIdentity

    value = dict(run_id=args.run_id, state="ADMITTED",
        observed_epoch=m.time(), business_sha=m.BASE, harness_sha="a"*40,
        app_id="b"*64, pg_id="c"*64, wave_id="offline-wave", app_image="offline-app",
        pg_image="offline-pg", policy_sha256="offline-policy",
        execution_config_sha256="offline-config", marker="synthetic-marker",
        system_identifier="123", hard_deadline_epoch=m.time()+1000)
    args.execution_expected = TrustedIdentity(tuple((k, value[k]) for k in BINDINGS))
    m.write_new(args.supervisor_lease, value)
    monkeypatch.setenv("V14_TEST_INSTANCE", "synthetic-marker")
    monkeypatch.setenv("V14_TEST_SYSTEM_IDENTIFIER", "123")
    monkeypatch.setattr(v14_test_database, "verified_test_url", lambda:
        make_url("postgresql+psycopg://127.0.0.1/factor02_control_test"))
    calls = []
    class Connection:
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass
        def execute(self, statement, *args):
            calls.append(str(statement))
            raise ConnectionError("synthetic unknown CREATE response")
    monkeypatch.setattr(sqlalchemy, "create_engine", lambda *a, **k:
        SimpleNamespace(connect=Connection, dispose=lambda: None))
    with pytest.raises(ConnectionError):
        with m.owned_database(None, args, {"harness_sha": "a"*40}):
            pytest.fail("No DB yielded after uncertain creation")
    assert len(calls) == 1 and calls[0].startswith("CREATE DATABASE")
    assert args.output.with_suffix(".db-intent.json").is_file()
    assert not args.output.with_suffix(".db-created.json").exists()


def test_output_failure_stops_once_and_preserves_primary_reason():
    calls = []
    def output_failure(value):
        raise OSError("synthetic disk failure")
    result = s.observe_loop(guard(), sample, output_failure,
        lambda reason: calls.append(("cancel", reason)),
        lambda reason: calls.append(("stop", reason)), clock=lambda: 0)
    assert result["status"] == "UNCONFIRMED" and result["cleanup"] == "RETAINED"
    assert [v[0] for v in calls] == ["cancel", "stop"]
    assert result["reason"] == "F02_OBSERVATION_FAILED"


@pytest.mark.parametrize("operation", ["exec_cgroup_cat", "top_rss", "exec_df"])
def test_normal_app_exit_during_resource_collection_requires_terminal_verification(operation):
    calls = []
    ticks = [0]
    def collect():
        if not calls:
            calls.append("observed")
            return sample()
        error = ValueError("F02_DOCKER_UNAVAILABLE")
        error.factor02_docker_diagnostic = dict(
            failure_stage="CONTAINER_RESOURCES", docker_operation=operation,
            target_role="APP", return_code=1, elapsed_ms=1, timeout_ms=5000,
            stdout_bytes=0, stderr_bytes=1, stderr_sha256="a"*64,
            stderr_class="CONTAINER_NOT_RUNNING")
        raise error
    result = s.observe_loop(guard(), collect, lambda value: None,
        lambda reason: calls.append("cancel"), lambda reason: calls.append("stop"),
        clock=lambda: ticks[0], sleep=lambda seconds: ticks.__setitem__(0, ticks[0]+seconds),
        # Running before collection, exited during the next collection.
        executor_finished=iter([False, False, True]).__next__)
    assert result == {"status": "EXIT_REQUIRES_VERIFICATION", "cleanup": "NOT_ATTEMPTED"}
    assert calls == ["observed"]


@pytest.mark.parametrize("change", [
    {"target_role": "PG"}, {"target_role": "BOTH"},
    {"stderr_class": "DAEMON_UNAVAILABLE"}, {"stderr_class": "CONTAINER_NOT_FOUND"},
    {"stderr_class": "PERMISSION_DENIED"}, {"docker_operation": "exec_psql"},
    {"failure_stage": "HOST_VHDX"}, {"return_code": None},
])
def test_exit_race_does_not_hide_unrelated_sampling_failures(change):
    ticks, calls = [0], []
    diagnostic = dict(failure_stage="CONTAINER_RESOURCES", docker_operation="exec_cgroup_cat",
        target_role="APP", return_code=1, elapsed_ms=1, timeout_ms=5000,
        stdout_bytes=0, stderr_bytes=1, stderr_sha256="a"*64,
        stderr_class="CONTAINER_NOT_RUNNING") | change
    attempts = [0]
    def collect():
        attempts[0] += 1
        if attempts[0] == 1:
            return sample()
        error = ValueError("F02_DOCKER_UNAVAILABLE")
        error.factor02_docker_diagnostic = diagnostic
        raise error
    result = s.observe_loop(guard(), collect, lambda value: None,
        lambda reason: calls.append("cancel"), lambda reason: calls.append("stop"),
        clock=lambda: ticks[0], sleep=lambda seconds: ticks.__setitem__(0, ticks[0]+seconds),
        executor_finished=iter([False, False, True]).__next__)
    assert result["status"] == "UNCONFIRMED" and result["cleanup"] == "RETAINED"
    assert calls == ["cancel", "stop"]


@pytest.mark.parametrize("operation", ["exec_cgroup_cat", "top_rss", "exec_df"])
def test_mid_exec_sigkill_137_on_normal_app_exit_requires_terminal_verification(operation):
    calls = []
    ticks = [0]
    def collect():
        if not calls:
            calls.append("observed")
            return sample()
        error = ValueError("F02_DOCKER_UNAVAILABLE")
        error.factor02_docker_diagnostic = dict(
            failure_stage="CONTAINER_RESOURCES", docker_operation=operation,
            target_role="APP", return_code=137, elapsed_ms=156, timeout_ms=5000,
            stdout_bytes=0, stderr_bytes=0, stderr_sha256="e"*64,
            stderr_class="OTHER")
        raise error
    result = s.observe_loop(guard(), collect, lambda value: None,
        lambda reason: calls.append("cancel"), lambda reason: calls.append("stop"),
        clock=lambda: ticks[0], sleep=lambda seconds: ticks.__setitem__(0, ticks[0]+seconds),
        executor_finished=iter([False, False, True]).__next__)
    assert result == {"status": "EXIT_REQUIRES_VERIFICATION", "cleanup": "NOT_ATTEMPTED"}
    assert calls == ["observed"]


@pytest.mark.parametrize("change", [
    {"target_role": "PG"}, {"return_code": 1}, {"stderr_bytes": 12},
    {"stderr_class": "DAEMON_UNAVAILABLE"}, {"docker_operation": "exec_psql"},
])
def test_mid_exec_sigkill_137_rejects_non_exit_or_pg_or_nonzero_stderr(change):
    ticks, calls = [0], []
    diagnostic = dict(
        failure_stage="CONTAINER_RESOURCES", docker_operation="exec_df",
        target_role="APP", return_code=137, elapsed_ms=156, timeout_ms=5000,
        stdout_bytes=0, stderr_bytes=0, stderr_sha256="e"*64,
        stderr_class="OTHER") | change
    attempts = [0]
    def collect():
        attempts[0] += 1
        if attempts[0] == 1:
            return sample()
        error = ValueError("F02_DOCKER_UNAVAILABLE")
        error.factor02_docker_diagnostic = diagnostic
        raise error
    result = s.observe_loop(guard(), collect, lambda value: None,
        lambda reason: calls.append("cancel"), lambda reason: calls.append("stop"),
        clock=lambda: ticks[0], sleep=lambda seconds: ticks.__setitem__(0, ticks[0]+seconds),
        executor_finished=iter([False, False, True]).__next__)
    assert result["status"] == "UNCONFIRMED" and result["cleanup"] == "RETAINED"
    assert calls == ["cancel", "stop"]


@pytest.mark.parametrize("case", ["first", "running", "identity", "stale", "deadline",
                                  "guard", "emit"])
def test_app_exit_race_keeps_initial_identity_freshness_budget_and_output_guards(case):
    ticks, calls, attempts = [0], [], [0]
    error = ValueError("F02_DOCKER_UNAVAILABLE")
    error.factor02_docker_diagnostic = dict(
        failure_stage="CONTAINER_RESOURCES", docker_operation="exec_cgroup_cat",
        target_role="APP", return_code=1, elapsed_ms=1, timeout_ms=5000,
        stdout_bytes=0, stderr_bytes=1, stderr_sha256="a"*64,
        stderr_class="CONTAINER_NOT_RUNNING")
    def collect():
        attempts[0] += 1
        if case != "first" and attempts[0] == 1:
            return sample()
        if case == "stale":
            ticks[0] += 11
        if case == "deadline":
            ticks[0] = 1470
        raise error
    checks = [0]
    def finished():
        checks[0] += 1
        if checks[0] <= 2 or case == "running":
            return False
        if case == "identity":
            raise ValueError("F02_EXECUTION_IDENTITY_CHANGED")
        return True
    def emit(value):
        if case == "emit":
            raise error  # Even a lookalike diagnostic is not a collect failure.
    resource = guard()
    if case == "guard":
        resource.check = lambda *a, **k: (_ for _ in ()).throw(error)
    result = s.observe_loop(resource, collect, emit,
        lambda reason: calls.append("cancel"), lambda reason: calls.append("stop"),
        clock=lambda: ticks[0], sleep=lambda seconds: ticks.__setitem__(0, ticks[0]+seconds),
        executor_finished=finished)
    assert result["status"] == "UNCONFIRMED" and result["cleanup"] == "RETAINED"
    assert calls == ["cancel", "stop"]


@pytest.mark.parametrize("change", [
    {"Id": "f"*64}, {"Image": "sha256:"+"f"*64},
    {"HostConfig": {"NetworkMode": "bridge"}},
    {"HostConfig": {"CgroupnsMode": "host"}},
])
def test_live_inspection_rejects_unowned_or_externally_networked_pg(monkeypatch, change):
    config = dict(Id="a"*64, Image="sha256:"+"b"*64,
        Config={"Labels": {"space.factor02.wave": "wave"}},
        HostConfig=dict(NanoCpus=2_000_000_000, Memory=3*m.GIB, MemorySwap=3*m.GIB,
            RestartPolicy={"Name": "no"}, NetworkMode="none", CgroupnsMode="private"),
        NetworkSettings={"Ports": {}}, Mounts=[])
    if "HostConfig" in change:
        config["HostConfig"].update(change["HostConfig"])
    else:
        config.update(change)
    monkeypatch.setattr(s, "docker", lambda *a, **k: json.dumps([config]))
    with pytest.raises(ValueError):
        s.container("a"*64, wave_id="wave", role="pg", image="sha256:"+"b"*64)


def test_initial_monitor_failure_revokes_lease_and_blocks_wave(monkeypatch, tmp_path):
    s.open_wave(tmp_path, dict(logical=0, allocated=0, identity={}))
    config = dict(arm_index=1, scale="Smoke", run_id="run")
    monkeypatch.setattr(s, "LiveObservation", lambda *a:
        SimpleNamespace(collect=lambda: (_ for _ in ()).throw(OSError("synthetic"))))
    monkeypatch.setattr(s, "verify_wave_inventory", lambda *a: None)
    result = monitor_with_arm_timing(config, tmp_path, tmp_path, tmp_path/"supervisor-1.json")
    assert result["status"] == "UNCONFIRMED" and result["cleanup"] == "RETAINED"
    assert json.loads((tmp_path/"lease.json").read_text())["state"] == "REVOKED"
    assert (tmp_path/"wave.blocked.json").is_file()
    with pytest.raises(ValueError, match="F02_WAVE_BLOCKED"):
        monitor_with_arm_timing(config, tmp_path, tmp_path, tmp_path/"supervisor-1.json")


def test_top_level_intervals_are_disjoint_from_inclusive_detail():
    ticks = iter(range(100))
    evidence = m.Evidence(clock=lambda: next(ticks))
    evidence.begin_root()
    for domain, stage in (("task_control", "enqueue"), ("task_control", "claim"),
                          ("business", "worker.execute")):
        with evidence.phase(domain, stage):
            with evidence.phase(domain, "nested"):
                pass
    evidence.freeze_root()
    value = evidence.serializable_root()
    assert len(value["top_level_intervals"]) == 3
    assert all(not v["inclusive"] for v in value["top_level_intervals"])
    assert value["top_level_unattributed_seconds"] >= 0


def test_host_preflight_cannot_accept_same_fallback_volume(monkeypatch, tmp_path):
    from scripts.diagnostics import factor_recovery_r6_host_disk_guard as disk

    monkeypatch.setattr(s, "docker", lambda *a: json.dumps(dict(OSType="linux")))
    monkeypatch.setattr(s, "measure_host", lambda p: dict(identity={"volume": "docker-volume"}))
    monkeypatch.setattr(disk, "checked_host_path", lambda p, **k: p)
    monkeypatch.setattr(disk, "fixed_volume", lambda *a: dict(identity="same-evidence-volume"))
    with pytest.raises(ValueError, match="F02_FALLBACK_VOLUME_NOT_INDEPENDENT"):
        s.host_preflight(tmp_path/"fake.vhdx", tmp_path, tmp_path)


def test_failed_primary_output_uses_fallback_and_never_reports_complete(monkeypatch, tmp_path):
    calls = []
    def writer(path, value):
        calls.append((path, value))
        if len(calls) == 1:
            raise OSError("synthetic primary volume loss")
    monkeypatch.setattr(s, "write_new", writer)
    result = s.persist_result(tmp_path/"primary"/"result.json", tmp_path/"fallback",
                              dict(status="COMPLETE", cleanup="CONFIRMED_OWNED_DATABASE_ABSENT"))
    assert result["status"] == "UNCONFIRMED" and result["primary_output_failed"]
    assert len(calls) == 2 and calls[1][0] == tmp_path/"fallback"/"result.json"


@pytest.mark.parametrize("status,commit", [("COMPLETE", "UNKNOWN"), ("FAILED", "CONFIRMED"),
                                           ("INCOMPLETE", "UNCONFIRMED")])
def test_missing_or_unknown_commit_cannot_be_cleaned(status, commit):
    intent, result, execution, facts = valid_cleanup()
    result.update(status=status, commit=commit)
    drops = []
    with pytest.raises(ValueError, match="F02_COMMIT_UNCONFIRMED"):
        s.cleanup_after_exit(intent, result, execution, facts, lambda *a: drops.append(a))
    assert not drops


@pytest.mark.parametrize("extra", ["unregistered-app", "another-pg"])
def test_wave_inventory_rejects_unregistered_resources_without_deleting(
        monkeypatch, tmp_path, extra):
    config = dict(arm_index=1, pg_id="pg", app_id="app", wave_id="wave", run_id="run")
    m.write_new(tmp_path/"claim-1.json", config)
    calls = []
    def listing(*args):
        calls.append(args)
        return "pg\napp\n"+extra if "--all" in args else "pg\napp"
    monkeypatch.setattr(s, "docker", listing)
    with pytest.raises(ValueError, match="F02_CONTAINER_COUNT"):
        s.verify_wave_inventory(config, tmp_path)
    assert all(args[0] == "ps" for args in calls)


def test_docker_calls_share_hard_deadline_and_cannot_extend_it(monkeypatch):
    monkeypatch.setattr(s.time, "monotonic", lambda: 9)
    calls = []
    def process(*args, **kwargs):
        calls.append(kwargs["timeout"])
        return SimpleNamespace(returncode=0, stdout=b"safe")
    monkeypatch.setattr(s.subprocess, "run", process)
    token = s.DOCKER_DEADLINE.set(10)
    try:
        assert s.docker("inspect", "synthetic-owned-id", timeout=15) == "safe"
        assert calls == [1]
        monkeypatch.setattr(s.time, "monotonic", lambda: 10)
        with pytest.raises(ValueError, match="F02_DEADLINE"):
            s.docker("inspect", "synthetic-owned-id")
        assert len(calls) == 1
    finally:
        s.DOCKER_DEADLINE.reset(token)


def test_another_vhdx_cannot_replace_the_wave_baseline():
    baseline = sample() | {"identity": {"volume": "other"}}
    with pytest.raises(ValueError, match="F02_WAVE_VHDX_IDENTITY"):
        m.ResourceGuard("Smoke", sample(), wave_started=0, arm_started=0,
                        wave_growth_start=baseline)


def test_host_preflight_rejects_vhdx_outside_docker_configuration(monkeypatch, tmp_path):
    from scripts.diagnostics import factor_recovery_r6_host_disk_guard as disk

    configured, other = tmp_path/"configured.vhdx", tmp_path/"other.vhdx"
    configured.write_bytes(b"synthetic configured disk")
    other.write_bytes(b"synthetic unrelated disk")
    monkeypatch.setattr(s, "docker", lambda *a: json.dumps(dict(OSType="linux")))
    monkeypatch.setattr(s, "measure_host", lambda p: dict(identity={"volume": "docker-volume"}))
    monkeypatch.setattr(disk, "checked_host_path", lambda p, **k: p)
    monkeypatch.setattr(disk, "fixed_volume", lambda p, *a: dict(identity=str(p)))
    monkeypatch.setattr(disk, "discover_vhdx", lambda: configured)
    with pytest.raises(ValueError, match="F02_CONFIGURED_VHDX_MISMATCH"):
        s.host_preflight(other, tmp_path/"primary", tmp_path/"fallback")


def test_owned_label_cannot_authorize_external_pg_volume(monkeypatch):
    config = dict(Id="a"*64, Image="sha256:"+"b"*64,
        Config={"Labels": {"space.factor02.wave": "wave"}},
        HostConfig=dict(NanoCpus=2_000_000_000, Memory=3*m.GIB, MemorySwap=3*m.GIB,
            RestartPolicy={"Name": "no"}, NetworkMode="none", CgroupnsMode="private"),
        NetworkSettings={"Ports": {}}, Mounts=[dict(Type="volume", Name="owned",
            Destination="/var/lib/postgresql/data")])
    volume = dict(Driver="local", Options={"type": "nfs"},
                  Labels={"space.factor02.wave": "wave"})
    monkeypatch.setattr(s, "docker", lambda *a:
        json.dumps([volume if a[0] == "volume" else config]))
    with pytest.raises(ValueError, match="F02_EXTERNAL_PG_VOLUME"):
        s.container("a"*64, wave_id="wave", role="pg", image="sha256:"+"b"*64)
    volume["Options"] = None
    assert s.container("a"*64, wave_id="wave", role="pg", image="sha256:"+"b"*64) == config


def test_early_connection_failure_retains_class_without_connection_text(tmp_path):
    output = tmp_path/"result.json"
    argv = ["--output", str(output), "--run-id", options().run_id]
    assert m.record_executor_failure(argv, ConnectionError("synthetic-private-connection-text"))
    value = json.loads(output.with_suffix(".failure.json").read_text())
    assert value["error_class"] == "ConnectionError"
    assert value["commit"] == "UNCONFIRMED" and value["cleanup"] == "RETAINED"
    assert "synthetic-private-connection-text" not in json.dumps(value)


def test_failure_prefix_writer_is_exclusive_and_is_not_retried(monkeypatch, tmp_path):
    calls = []
    def denied(*args):
        calls.append(args)
        raise PermissionError("synthetic denied output")
    monkeypatch.setattr(m, "write_new", denied)
    assert not m.record_executor_failure(["--output", str(tmp_path/"result.json"),
        "--run-id", options().run_id], ConnectionError("synthetic"))
    assert len(calls) == 1


@pytest.mark.parametrize("case,reason", [
    ("root", "F02_ROOT_TIMEOUT"), ("database", "F02_DATABASE_GROWTH"),
    ("disk", "F02_ARM_DISK_GROWTH"), ("app_rss", "F02_APP_MEMORY"),
    ("pg_peak", "F02_PG_MEMORY"), ("unknown", "F02_TERMINAL_METRICS_UNKNOWN"),
    ("deadline", "F02_DEADLINE"),
])
def test_exit_sampling_gap_cannot_admit_an_over_budget_result(case, reason):
    host = sample()
    app = dict(peak=m.GIB, rss_peak=m.GIB, cpu_usec=100, oom=False)
    pg = dict(peak=m.GIB, cpu_usec=100, oom=False)
    db_bytes, root_seconds, now = 100, 899, 1000
    guard().check_terminal(host, app, pg, db_bytes, root_seconds, now=now)
    if case == "root":
        root_seconds = 900
    elif case == "database":
        db_bytes = m.GIB//2
    elif case == "disk":
        host["allocated"] += m.GIB
    elif case == "app_rss":
        app["rss_peak"] = 2.75*m.GIB
    elif case == "pg_peak":
        pg["peak"] = 2.7*m.GIB
    elif case == "unknown":
        app["oom"] = None
    elif case == "deadline":
        now = 1800
    with pytest.raises(ValueError, match=reason):
        guard().check_terminal(host, app, pg, db_bytes, root_seconds, now=now)


def test_cgroup_snapshot_retains_peak_cpu_and_oom_and_rejects_unknown():
    assert m.parse_cgroup(["123", "usage_usec 456", "oom 0", "oom_kill 1"]) == {
        "peak": 123, "cpu_usec": 456, "oom": True}
    assert m.parse_cgroup(["123", "usage_usec 456", "oom 1", "oom_kill 0"])["oom"]
    for rows in ([], ["unknown"], ["123", "user_usec 456"]):
        with pytest.raises(ValueError):
            m.parse_cgroup(rows)


def test_live_memory_threshold_uses_cgroup_current_instead_of_cli_cache_adjustment():
    value = m.parse_cgroup(["999", "1234", "usage_usec 456", "oom 0", "oom_kill 0"],
                           with_current=True)
    assert value == dict(current=999, peak=1234, cpu_usec=456, oom=False)
    with pytest.raises(ValueError, match="F02_CGROUP_CURRENT_UNAVAILABLE"):
        m.parse_cgroup(["unknown", "1234", "usage_usec 456", "oom 0", "oom_kill 0"],
                       with_current=True)


def test_cancellation_grace_keeps_observing_and_stops_immediately_on_oom():
    clock, calls, samples = [0], [], [sample() | {"cancel_requested": True},
                                    sample() | {"app_oom": True}]
    result = s.observe_loop(guard(), lambda: samples.pop(0), lambda value: None,
        lambda reason: calls.append("cancel"), lambda reason: calls.append("stop"),
        clock=lambda: clock[0], sleep=lambda seconds: clock.__setitem__(0, clock[0]+seconds))
    assert clock[0] < 330 and samples == []
    assert result["reason"] == "F02_USER_CANCEL" and result["secondary_reason"] == "F02_OOM"
    assert result["cleanup"] == "RETAINED" and calls == ["cancel", "stop"]


def test_failed_exit_observation_cannot_escape_the_finite_stop_path():
    clock, calls, checks = [0], [], [False, ConnectionError("synthetic exit API failure")]
    def finished():
        value = checks.pop(0)
        if isinstance(value, Exception):
            raise value
        return value
    result = s.observe_loop(guard(), sample, lambda value: None,
        lambda reason: calls.append("cancel"), lambda reason: calls.append("stop"),
        executor_finished=finished, clock=lambda: clock[0],
        sleep=lambda seconds: clock.__setitem__(0, clock[0]+seconds))
    assert result["status"] == "UNCONFIRMED" and result["cleanup"] == "RETAINED"
    assert calls == ["cancel", "stop"]


def test_lost_supervisor_forces_only_own_executor_within_ten_seconds(monkeypatch):
    clock, attempts, exits = [0], [], []
    def lease(*args, **kwargs):
        attempts.append(1)
        if len(attempts) == 1:
            return {"hard_deadline_epoch": 1000}
        raise ValueError("F02_SUPERVISOR_STALE")
    class StopForTest(BaseException):
        pass
    def exit_own(code):
        exits.append(code)
        raise StopForTest()
    ticks = iter((1, 12))
    class Watch:
        def wait(self, seconds):
            clock[0] = next(ticks)
            return False
    class ImmediateThread:
        def __init__(self, *, target, **kwargs):
            self.target = target
        def start(self):
            self.target()
    monkeypatch.setattr(m, "verify_lease", lease)
    monkeypatch.setattr(m, "time", lambda: clock[0])
    monkeypatch.setattr(m.os, "_exit", exit_own)
    monkeypatch.setattr(m.threading, "Thread", ImmediateThread)
    evidence = m.Evidence()
    evidence.watch_stop = Watch()
    with pytest.raises(StopForTest):
        evidence.watch_supervisor(None, SimpleNamespace(**vars(options()), execution_expected=None))
    assert exits == [86] and clock[0] == 12


def test_cancel_confirmation_reserves_sampling_and_finite_stop_inside_330_seconds():
    clock, stopping = [0], []
    def collect():
        value = sample() | {"sampled": clock[0], "cancel_requested": True}
        clock[0] += 10  # Maximum fresh sample latency, including during cancellation.
        return value
    def stop(reason):
        stopping.append(clock[0])
        clock[0] += 45  # Exact-ID inspection, finite stop and exit observation.
        return False
    result = s.observe_loop(guard(), collect, lambda value: None, lambda reason: None,
        stop, clock=lambda: clock[0],
        sleep=lambda seconds: clock.__setitem__(0, clock[0]+seconds))
    assert result["status"] == "UNCONFIRMED" and result["cleanup"] == "RETAINED"
    assert len(stopping) == 1 and clock[0]-10 <= 330


def test_sql_attribution_does_not_recompile_the_same_orm_shape_for_every_event(monkeypatch):
    from sqlalchemy import column, select, table

    statement = select(table("job_run", column("id")))
    compiled = statement.compile()
    original, calls = type(statement).get_final_froms, []
    def froms(node):
        calls.append(1)
        return original(node)
    monkeypatch.setattr(type(statement), "get_final_froms", froms)
    evidence = m.Evidence()
    evidence.begin_root()
    with m.area("business", "worker.execute"):
        for _ in range(100):
            context = SimpleNamespace(compiled=compiled)
            evidence.before(None, None, "SELECT job_run.id FROM job_run", None, context, False)
            evidence.end(context)
    frozen = evidence.freeze_root()
    assert frozen["sql_attempts"] == {"SELECT": 100}
    assert set(key[0] for key in frozen["sql"]) == {"task_control"}
    assert len(calls) == 1


@pytest.fixture
def active_disk(monkeypatch, tmp_path):
    from scripts.diagnostics import factor_recovery_r6_host_disk_guard as disk

    path = tmp_path / "docker_data.vhdx"
    path.write_bytes(b"x" * 128)
    metadata = disk.file_metadata(path)
    state = dict(metadata=metadata, reads=0, allocations=[64, 96], volumes=["volume"] * 3,
                 configured=path, elapsed=0, wall_elapsed=0, changes={})
    def stat(p, *args):
        state["reads"] += 1
        if state["reads"] > 1:
            for key, delta in state["changes"].items():
                state["metadata"][key] += delta
        return dict(state["metadata"], path=str(p))
    monkeypatch.setattr(disk, "file_metadata", stat)
    monkeypatch.setattr(disk, "discover_vhdx", lambda: state["configured"])
    monkeypatch.setattr(disk, "fixed_volume", lambda *a: dict(
        root=str(tmp_path), identity=state["volumes"].pop(0), drive_type=3))
    monkeypatch.setattr(disk, "disk_metrics", lambda *a: dict(
        total_bytes=1000, free_bytes=500-state["reads"]))
    monkeypatch.setattr(m, "allocated_bytes", lambda p: state["allocations"].pop(0))
    monkeypatch.setattr(m, "monotonic", lambda: 10 if not state["reads"] else
                        10+state["elapsed"])
    monkeypatch.setattr(m, "time", lambda: 100 if not state["reads"] else
                        100+state["wall_elapsed"])
    return path, state


@pytest.mark.parametrize("field,increment", [("modified_ns", 1), ("size", 32)])
def test_active_vhdx_dynamic_growth_is_not_replacement(active_disk, monkeypatch, field, increment):
    path, state = active_disk
    state["changes"] = {field: increment}
    value = m.measure_host(path)
    assert value["logical"] == state["metadata"]["size"]
    assert value["allocated"] == 96
    assert value["host_free"] <= 499


@pytest.mark.parametrize("field", ["device", "inode"])
def test_active_vhdx_replacement_during_allocation_is_rejected(active_disk, monkeypatch, field):
    path, state = active_disk
    def replace(p):
        state["metadata"][field] += 1
        return 64
    monkeypatch.setattr(m, "allocated_bytes", replace)
    with pytest.raises(ValueError, match="F02_VHDX_IDENTITY"):
        m.measure_host(path)


def test_active_vhdx_volume_replacement_is_rejected(active_disk):
    path, state = active_disk
    state["volumes"][1] = "replacement"
    with pytest.raises(ValueError, match="F02_VHDX_IDENTITY"):
        m.measure_host(path)


def test_active_vhdx_configuration_mismatch_is_rejected(active_disk):
    path, state = active_disk
    state["configured"] = path.with_name("other.vhdx")
    with pytest.raises(ValueError, match="F02_CONFIGURED_VHDX_MISMATCH"):
        m.measure_host(path)


@pytest.mark.parametrize("value", [None, 0, -1, True, float("nan")])
def test_active_vhdx_unknown_allocation_is_not_zero(active_disk, value):
    path, state = active_disk
    state["allocations"] = [value, value]
    with pytest.raises(ValueError, match="F02_ALLOCATED_SIZE_FAILED"):
        m.measure_host(path)


@pytest.mark.parametrize("elapsed,wall", [(6, 6), (-1, 0), (1, -1), (1, 6), (0, float("nan"))])
def test_active_vhdx_stale_or_changed_clock_is_rejected(active_disk, elapsed, wall):
    path, state = active_disk
    state.update(elapsed=elapsed, wall_elapsed=wall)
    with pytest.raises(ValueError, match="F02_SAMPLE_STALE"):
        m.measure_host(path)


def test_active_vhdx_capacity_shrink_is_unconfirmed(active_disk):
    path, state = active_disk
    state["allocations"] = [96, 64]
    with pytest.raises(ValueError, match="F02_VHDX_CAPACITY_INCONSISTENT"):
        m.measure_host(path)


@pytest.fixture
def preflight_cli(monkeypatch, tmp_path):
    from scripts.diagnostics import factor_recovery_r6_host_disk_guard as disk

    primary, fallback = tmp_path/"primary", tmp_path/"fallback"
    primary.mkdir()
    fallback.mkdir()
    output = primary/"preflight.json"
    argv = ["factor02", "--preflight", "--evidence", str(primary), "--fallback", str(fallback),
            "--output", str(output)]
    monkeypatch.setattr("sys.argv", argv)
    monkeypatch.setattr(s, "docker", lambda *a: "linux")
    monkeypatch.setattr(disk, "discover_vhdx", lambda p: tmp_path/"fake.vhdx")
    monkeypatch.setattr(s, "host_preflight", lambda *a: sample())
    return primary, fallback, output, argv


@pytest.mark.parametrize("begin", [False, True])
def test_preflight_reports_actual_wave_creation(preflight_cli, begin):
    primary, _, output, argv = preflight_cli
    if begin:
        argv.append("--begin-wave")
    assert s.main() == 0
    result = json.loads(output.read_text())
    assert result["wave_started"] is begin
    assert (primary/"wave.json").exists() is begin


def test_begin_wave_cannot_overwrite_existing_or_closed_wave(preflight_cli):
    primary, _, output, argv = preflight_cli
    wave = s.open_wave(primary, sample())
    m.write_new(primary/"wave.blocked.json", {"status": "UNCONFIRMED"})
    before = (primary/"wave.json").read_bytes()
    argv.append("--begin-wave")
    assert s.main() == 2
    assert (primary/"wave.json").read_bytes() == before
    assert json.loads(output.read_text())["wave_started"] is False
    assert json.loads(before) == wave


def test_wave_survives_receipt_write_failure_without_restarting_budget(
        preflight_cli, monkeypatch, capsys):
    primary, _, output, argv = preflight_cli
    argv.append("--begin-wave")
    writer = s.write_new
    def fail_receipt(path, value):
        if Path(path) == output:
            raise OSError("synthetic private output detail")
        writer(path, value)
    monkeypatch.setattr(s, "write_new", fail_receipt)
    assert s.main() == 2
    result = json.loads(capsys.readouterr().out)
    assert result["wave_started"] is True
    assert result["error_code"] == "F02_PREFLIGHT_RECEIPT_FAILED"
    before = (primary/"wave.json").read_bytes()
    assert s.main() == 2
    assert (primary/"wave.json").read_bytes() == before


def test_initial_failure_records_safe_stage_and_code(monkeypatch, tmp_path):
    s.open_wave(tmp_path, sample())
    monkeypatch.setattr(s, "verify_wave_inventory", lambda *a:
                        (_ for _ in ()).throw(ValueError("F02_CONTAINER_COUNT")))
    monkeypatch.setattr(s, "LiveObservation", lambda *a: SimpleNamespace())
    result = monitor_with_arm_timing(dict(arm_index=1, scale="Smoke", run_id="run"),
                       tmp_path, tmp_path, tmp_path/"supervisor-1.json")
    assert result["failure_stage"] == "WAVE_INVENTORY"
    assert result["error_code"] == "F02_CONTAINER_COUNT"
    assert result["error_class"] == "ValueError"


@pytest.mark.parametrize("point", ["constructor", "claim", "first_evidence", "lease"])
def test_every_initial_failure_closes_wave_and_never_issues_admission(
        monkeypatch, tmp_path, point):
    s.open_wave(tmp_path, sample())
    monkeypatch.setattr(s, "verify_wave_inventory", lambda *a: None)
    def observer(*a):
        if point == "constructor":
            raise ValueError("F02_fake_password_not_a_whitelisted_code")
        return SimpleNamespace(collect=lambda: sample() | {"sampled": s.time.monotonic()})
    monkeypatch.setattr(s, "LiveObservation", observer)
    writer, renew = s.write_new, s.renew_lease
    def write(path, value):
        if ((point == "claim" and Path(path).name == "claim-1.json") or
                (point == "first_evidence" and Path(path).name.startswith("sample-"))):
            raise OSError("synthetic private connection detail")
        writer(path, value)
    def lease(path, value):
        if point == "lease" and value["state"] == "ADMITTED":
            raise OSError("synthetic private connection detail")
        renew(path, value)
    monkeypatch.setattr(s, "write_new", write)
    monkeypatch.setattr(s, "renew_lease", lease)
    result = monitor_with_arm_timing(dict(arm_index=1, scale="Smoke", run_id="run",
        harness_sha="a"*40,
        app_id="b"*64, pg_id="c"*64, app_image="app", pg_image="pg"),
        tmp_path, tmp_path, tmp_path/"supervisor-1.json")
    assert result["status"] == "UNCONFIRMED" and result["cleanup"] == "RETAINED"
    assert json.loads((tmp_path/"lease.json").read_text())["state"] == "REVOKED"
    assert (tmp_path/"wave.blocked.json").is_file()
    assert "private" not in json.dumps(result) and "password" not in json.dumps(result)
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    with pytest.raises(ValueError, match="F02_WAVE_BLOCKED"):
        monitor_with_arm_timing(dict(arm_index=1, scale="Smoke", run_id="run"),
                  tmp_path, tmp_path, tmp_path/"supervisor-1.json")
    assert before == {p.name: p.read_bytes() for p in tmp_path.iterdir()}


@pytest.mark.parametrize("kind", ["network", "reparse", "symlink"])
def test_active_vhdx_path_checks_are_retained(active_disk, monkeypatch, kind):
    import stat

    path, _ = active_disk
    original = Path.lstat
    def metadata(p, *a, **k):
        value = original(p, *a, **k)
        if p == path:
            return SimpleNamespace(st_mode=stat.S_IFLNK if kind == "symlink" else value.st_mode,
                                   st_file_attributes=0x400 if kind == "reparse" else 0)
        return value
    monkeypatch.setattr(Path, "lstat", metadata)
    with pytest.raises(ValueError):
        m.measure_host("//server/private.vhdx" if kind == "network" else path)


def test_active_vhdx_allocation_read_error_is_not_a_zero_sample(active_disk, monkeypatch):
    path, _ = active_disk
    def unavailable(p):
        raise OSError("synthetic allocation unavailable")
    monkeypatch.setattr(m, "allocated_bytes", unavailable)
    with pytest.raises(OSError):
        m.measure_host(path)


def test_active_vhdx_real_replacement_cannot_supply_another_files_allocation(
        active_disk, monkeypatch):
    import os

    path, _ = active_disk
    replacement = path.with_name("replacement.vhdx")
    replacement.write_bytes(b"y" * 128)
    def allocation(p):
        if os.name == "nt":
            with pytest.raises(PermissionError):
                os.replace(replacement, p)  # The held Windows read handle denies deletion.
        else:
            os.replace(replacement, p)
        return 64
    monkeypatch.setattr(m, "allocated_bytes", allocation)
    if os.name == "nt":
        assert m.measure_host(path)["allocated"] == 64
        assert path.read_bytes() == b"x" * 128
    else:
        # Use real pathname metadata too: the held fd still identifies the old inode.
        from scripts.diagnostics import factor_recovery_r6_host_disk_guard as disk
        monkeypatch.setattr(disk, "file_metadata", lambda p: dict(
            path=str(p), size=p.stat().st_size, device=p.stat().st_dev,
            inode=p.stat().st_ino, modified_ns=p.stat().st_mtime_ns))
        with pytest.raises(ValueError, match="F02_VHDX_IDENTITY"):
            m.measure_host(path)


@pytest.mark.parametrize("field", ["logical", "allocated"])
def test_active_sampler_does_not_relax_wave_growth_limit(field):
    initial = sample()
    initial[field] += 10*m.GIB
    baseline = dict(initial, **{field: initial[field]-8*m.GIB})
    resource = m.ResourceGuard("Medium", initial, wave_started=0, arm_started=0,
                               wave_growth_start=baseline)
    with pytest.raises(ValueError, match="F02_WAVE_DISK_GROWTH"):
        resource.check(initial, now=0)


@pytest.mark.parametrize("phase,stage,code", [
    ("container", "CONTAINER_IDENTITY", "F02_CONTAINER_BOUNDARY"),
    ("pg", "PG_IDENTITY", "F02_PG_CONFIGURATION"),
    ("host", "HOST_VHDX", "F02_ALLOCATED_SIZE_FAILED"),
    ("metrics", "CONTAINER_RESOURCES", "F02_CONTAINER_RESOURCES_FAILED"),
    ("guard", "RESOURCE_GUARD", "F02_HOST_RAM"),
])
def test_real_initial_observation_failure_stages(monkeypatch, tmp_path, phase, stage, code):
    s.open_wave(tmp_path, sample())
    config = dict(arm_index=1, scale="Smoke", run_id="00000000-0000-0000-0000-000000000001",
        wave_id="00000000-0000-0000-0000-000000000002", harness_sha="a"*40,
        output_name="arm-1.json", marker="synthetic", system_identifier="123",
        vhdx="synthetic.vhdx", app_id="b"*64, pg_id="c"*64)
    def inspected(self):
        if phase == "container":
            raise ValueError("F02_CONTAINER_BOUNDARY")
        return {}, {}
    def query(self, sql, database):
        if phase == "pg":
            return "{}"
        return json.dumps(dict(version=17, marker="synthetic", system_identifier="123",
            shared_buffers=m.GIB//2, work_mem=4*1024**2, max_connections=20,
            autovacuum="on")) if "json_build_object" in sql else (
                "template0\ntemplate1\npostgres\nfactor02_control_test")
    def host(*a, **k):
        raise ValueError("F02_ALLOCATED_SIZE_FAILED")
    monkeypatch.setattr(s.LiveObservation, "inspected", inspected)
    monkeypatch.setattr(s.LiveObservation, "query", query)
    monkeypatch.setattr(s, "verify_wave_inventory", lambda *a: None)
    monkeypatch.setattr(s, "host_preflight", host if phase == "host" else lambda *a, **k: sample())
    monkeypatch.setattr(s, "docker", lambda *a, **k:
                        (_ for _ in ()).throw(RuntimeError("synthetic password=never-log")))
    if phase == "guard":
        monkeypatch.setattr(s.LiveObservation, "_collect", lambda self:
                            sample() | {"sampled": s.time.monotonic(), "host_ram_free": 0})
    result = monitor_with_arm_timing(config, tmp_path, tmp_path, tmp_path/"supervisor-1.json")
    assert (result["failure_stage"], result["error_code"]) == (stage, code)
    assert result["run_id"] == config["run_id"] and result["arm_index"] == 1
    assert result["lease_revocation"] == result["wave_closure"] == "CONFIRMED"
    assert "never-log" not in json.dumps(result)


@pytest.mark.parametrize("failure", ["lease", "primary_block", "all_block", "receipt"])
def test_failure_protections_are_attempted_independently(monkeypatch, tmp_path, failure):
    primary, fallback = tmp_path/"primary", tmp_path/"fallback"
    primary.mkdir()
    fallback.mkdir()
    s.open_wave(primary, sample())
    monkeypatch.setattr(s, "LiveObservation", lambda *a: SimpleNamespace())
    monkeypatch.setattr(s, "verify_wave_inventory", lambda *a:
                        (_ for _ in ()).throw(ValueError("F02_CONTAINER_COUNT")))
    writer, attempted = s.write_new, []
    def write(path, value):
        path = Path(path)
        attempted.append(path.name)
        if ((failure == "lease" and path.name == "lease.pending") or
            (failure == "primary_block" and path == primary/"wave.blocked.json") or
            (failure == "all_block" and path.name == "wave.blocked.json") or
            (failure == "receipt" and path.name == "supervisor-1.json")):
            raise OSError("synthetic private data")
        writer(path, value)
    monkeypatch.setattr(s, "write_new", write)
    result = monitor_with_arm_timing(dict(arm_index=1, scale="Smoke", run_id="run"),
                       primary, fallback, primary/"supervisor-1.json")
    assert result["cleanup"] == "RETAINED" and result["status"] == "UNCONFIRMED"
    assert {"lease.pending", "wave.blocked.json", "supervisor-1.json"} <= set(attempted)
    if failure == "lease":
        assert result["lease_revocation"] == "UNCONFIRMED"
    elif failure == "all_block":
        assert result["wave_closure"] == "UNCONFIRMED"
    elif failure == "receipt":
        assert result["receipt_persistence"] == "UNCONFIRMED"
    if failure != "all_block":
        with pytest.raises(ValueError, match="F02_WAVE_BLOCKED"):
            monitor_with_arm_timing(dict(arm_index=1, scale="Smoke", run_id="run"),
                      primary, fallback, primary/"supervisor-1.json")


@pytest.mark.parametrize("partial", [False, True])
def test_wave_write_failure_never_claims_success_or_resets_clock(
        preflight_cli, monkeypatch, partial):
    primary, _, output, argv = preflight_cli
    argv.append("--begin-wave")
    writer = s.write_new
    def fail_wave(path, value):
        if Path(path).name == "wave.json":
            if partial:
                Path(path).write_bytes(b'{"started_monotonic":')
            raise OSError("synthetic write failure")
        writer(path, value)
    monkeypatch.setattr(s, "write_new", fail_wave)
    assert s.main() == 2
    result = json.loads(output.read_text())
    assert result["wave_started"] is (None if partial else False)
    assert result["wave_persistence"] == ("UNCONFIRMED" if partial else "NOT_CREATED")
    if partial:
        before = (primary/"wave.json").read_bytes()
        with pytest.raises(ValueError, match="F02_WAVE_EXISTS"):
            s.open_wave(primary, sample())
        assert (primary/"wave.json").read_bytes() == before


@pytest.mark.parametrize("changes,code", [
    ({"host_ram_free": 9*m.GIB}, "F02_HOST_RAM"),
    ({"host_free": 19*m.GIB}, "F02_HOST_DISK"),
])
def test_initial_host_floors_stay_stricter_than_running_floors(changes, code):
    value = sample() | changes
    guard().check(value, now=0)
    with pytest.raises(ValueError, match=code):
        guard().check(value, now=0, preflight=True)


@pytest.mark.parametrize("exc", [ValueError("F02_password=synthetic-secret"),
    RuntimeError("synthetic-secret"), type("synthetic_secret_class", (Exception,), {})(
        "synthetic-secret")])
def test_unknown_errors_never_publish_messages_or_arbitrary_class_names(exc):
    value = s.safe_failure(exc)
    assert value["error_code"] == "F02_UNKNOWN_EXCEPTION"
    assert "secret" not in json.dumps(value) and "password" not in json.dumps(value)


def test_configuration_is_checked_again_after_allocation(active_disk, monkeypatch):
    path, state = active_disk
    def allocation(p):
        state["configured"] = path.with_name("other.vhdx")
        return 64
    monkeypatch.setattr(m, "allocated_bytes", allocation)
    with pytest.raises(ValueError, match="F02_CONFIGURED_VHDX_MISMATCH"):
        m.measure_host(path)


@pytest.mark.parametrize("change,code", [
    ({"scale": "Small"}, "F02_ARM_ORDER"),
    ({"arm_index": 2}, "F02_WAVE_VALIDATION_FAILED"),
])
def test_initial_wave_validation_also_revokes_and_closes(monkeypatch, tmp_path, change, code):
    s.open_wave(tmp_path, sample())
    config = dict(arm_index=1, scale="Smoke", run_id="run") | change
    result = monitor_with_arm_timing(config, tmp_path, tmp_path,
                       tmp_path/f"supervisor-{config['arm_index']}.json")
    assert result["failure_stage"] == "WAVE_VALIDATION"
    assert result["error_code"] == code
    assert (tmp_path/"wave.blocked.json").exists()
    assert json.loads((tmp_path/"lease.json").read_text())["state"] == "REVOKED"


@pytest.mark.parametrize("stderr,classification", [
    (b"Cannot connect to the Docker daemon", "DAEMON_UNAVAILABLE"),
    (b"No such container: synthetic", "CONTAINER_NOT_FOUND"),
    (b"Container synthetic is not running", "CONTAINER_NOT_RUNNING"),
    (b"permission denied", "PERMISSION_DENIED"),
    (b"OCI runtime exec failed", "RUNTIME_EXEC_ERROR"),
    (b"no space left on device", "RESOURCE_EXHAUSTED"),
    (b"unknown flag: synthetic", "INVALID_REQUEST"),
    (b"unrecognized synthetic failure", "OTHER"),
])
def test_docker_failure_has_only_safe_structured_evidence(monkeypatch, stderr, classification):
    import hashlib

    secret = b" postgresql://synthetic:synthetic-secret@invalid/db TOKEN=synthetic-secret"
    stderr += secret
    calls = []
    def run(*args, **kwargs):
        calls.append((args, kwargs))
        return SimpleNamespace(returncode=125, stdout=secret, stderr=stderr)
    monkeypatch.setattr(s.subprocess, "run", run)
    token = s.ADMISSION_STAGE.set("CONTAINER_RESOURCES")
    try:
        with pytest.raises(ValueError, match="^F02_DOCKER_UNAVAILABLE$") as failure:
            s.docker("stats", "--no-stream", "synthetic-app", "synthetic-pg")
    finally:
        s.ADMISSION_STAGE.reset(token)
    safe = s.safe_failure(failure.value, "CONTAINER_RESOURCES")
    assert safe["error_code"] == "F02_DOCKER_UNAVAILABLE"
    diagnostic = safe["docker_failure"]
    assert set(diagnostic) == {"failure_stage", "docker_operation", "target_role",
        "return_code", "elapsed_ms", "timeout_ms", "stdout_bytes", "stderr_bytes",
        "stderr_sha256", "stderr_class"}
    assert diagnostic == diagnostic | dict(failure_stage="CONTAINER_RESOURCES",
        docker_operation="stats", target_role="BOTH", return_code=125,
        timeout_ms=5000, stdout_bytes=len(secret), stderr_bytes=len(stderr),
        stderr_sha256=hashlib.sha256(stderr).hexdigest(), stderr_class=classification)
    assert diagnostic["elapsed_ms"] >= 0
    assert "synthetic-secret" not in json.dumps(safe)
    assert "postgresql" not in json.dumps(safe)
    assert "synthetic-app" not in json.dumps(safe)
    assert len(calls) == 1


@pytest.mark.parametrize("kind,classification", [
    ("timeout", "TIMEOUT"), ("missing", "CLIENT_UNAVAILABLE"),
    ("permission", "PERMISSION_DENIED"), ("os", "OTHER"),
])
def test_docker_launch_failures_are_safe_and_not_retried(monkeypatch, kind, classification):
    import subprocess

    failures = dict(timeout=subprocess.TimeoutExpired(
        ["docker", "synthetic-secret"], 5, output=b"synthetic-secret",
        stderr=b"password=synthetic-secret"), missing=FileNotFoundError("synthetic-secret"),
        permission=PermissionError("synthetic-secret"), os=OSError("synthetic-secret"))
    calls = []
    def run(*args, **kwargs):
        calls.append(1)
        raise failures[kind]
    monkeypatch.setattr(s.subprocess, "run", run)
    with pytest.raises(type(failures[kind])) as failure:
        s.docker("info")
    safe = s.safe_failure(failure.value)
    assert safe["docker_failure"]["stderr_class"] == classification
    assert safe["docker_failure"]["return_code"] is None
    assert "synthetic-secret" not in (json.dumps(safe)+str(failure.value)+repr(failure.value))
    assert len(calls) == 1
    if kind != "timeout":
        assert safe["docker_failure"]["stderr_bytes"] is None
        assert safe["docker_failure"]["stderr_sha256"] is None


@pytest.mark.parametrize("args,operation,role", [
    (("stats", "app", "pg"), "stats", "BOTH"),
    (("exec", "app", "cat", "/sys/fs/cgroup/memory.current"), "exec_cgroup_cat", "APP"),
    (("top", "app", "-eo", "rss"), "top_rss", "APP"),
    (("exec", "pg", "df", "-B1", "--output=avail", "/data"), "exec_df", "PG"),
    (("exec", "--user", "postgres", "pg", "psql", "-c", "private"), "exec_psql", "PG"),
    (("inspect", "app"), "inspect", "APP"),
    (("volume", "inspect", "private"), "inspect", "PG"),
    (("ps", "--quiet"), "ps", "BOTH"),
    (("info",), "info", "BOTH"),
    (("exec", "app", "unexpected", "private"), "other", "APP"),
])
def test_docker_operation_and_role_are_fixed_not_command_arguments(
        monkeypatch, args, operation, role):
    monkeypatch.setattr(s.subprocess, "run", lambda *a, **k:
        SimpleNamespace(returncode=1, stdout=b"", stderr=b"private"))
    token = s.DOCKER_TARGETS.set({"APP": "app", "PG": "pg"})
    try:
        with pytest.raises(ValueError) as failure:
            s.docker(*args)
    finally:
        s.DOCKER_TARGETS.reset(token)
    value = s.safe_failure(failure.value)["docker_failure"]
    assert value["docker_operation"] == operation and value["target_role"] == role
    assert "private" not in json.dumps(value)


def test_docker_success_preserves_bytes_decoding_without_failure_record(monkeypatch):
    monkeypatch.setattr(s.subprocess, "run", lambda *a, **k:
        SimpleNamespace(returncode=0, stdout='{"value":"中文"}\n'.encode()))
    records = []
    token = s.DOCKER_FAILURES.set(records)
    try:
        assert s.docker("info") == '{"value":"中文"}\n'
    finally:
        s.DOCKER_FAILURES.reset(token)
    assert records == []


@pytest.mark.parametrize("broken_diagnostic", [False, True])
def test_docker_initial_failure_persists_diagnostic_revokes_and_blocks(
        monkeypatch, tmp_path, broken_diagnostic):
    s.open_wave(tmp_path, sample())
    config = dict(arm_index=1, scale="Smoke", run_id="run", app_id="app", pg_id="pg")
    monkeypatch.setattr(s.subprocess, "run", lambda *a, **k:
        SimpleNamespace(returncode=1, stdout=b"", stderr=b"permission denied synthetic-secret"))
    def collect():
        s.ADMISSION_STAGE.set("CONTAINER_RESOURCES")
        return s.docker("top", "app", "-eo", "rss")
    monkeypatch.setattr(s, "LiveObservation", lambda *a: SimpleNamespace(collect=collect))
    monkeypatch.setattr(s, "verify_wave_inventory", lambda *a: None)
    if broken_diagnostic:
        monkeypatch.setattr(s, "docker_diagnostic", lambda *a, **k:
            (_ for _ in ()).throw(RuntimeError("synthetic-secret")))
    result = monitor_with_arm_timing(config, tmp_path, tmp_path, tmp_path/"supervisor-1.json")
    assert result["status"] == "UNCONFIRMED" and result["cleanup"] == "RETAINED"
    assert result["docker_failures"] == [result["docker_failure"]]
    assert result["docker_failure"]["docker_operation"] == (
        "other" if broken_diagnostic else "top_rss")
    assert result["docker_failure"]["target_role"] == ("BOTH" if broken_diagnostic else "APP")
    for name in ("supervisor-1.json", "wave.blocked.json"):
        value = json.loads((tmp_path/name).read_text())
        assert value["docker_failures"] == result["docker_failures"]
        assert "synthetic-secret" not in json.dumps(value)
    assert json.loads((tmp_path/"lease.json").read_text())["state"] == "REVOKED"
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    with pytest.raises(ValueError, match="F02_WAVE_BLOCKED"):
        monitor_with_arm_timing(config, tmp_path, tmp_path, tmp_path/"supervisor-1.json")
    assert before == {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    assert s.DOCKER_FAILURES.get() is None and s.DOCKER_TARGETS.get() is None


def test_diagnostic_failure_cannot_turn_docker_error_into_success(monkeypatch):
    monkeypatch.setattr(s.subprocess, "run", lambda *a, **k:
        SimpleNamespace(returncode=1, stdout=b"", stderr=b"synthetic-secret"))
    monkeypatch.setattr(s, "docker_diagnostic", lambda *a, **k:
        (_ for _ in ()).throw(RuntimeError("synthetic-secret")))
    with pytest.raises(ValueError, match="^F02_DOCKER_UNAVAILABLE$") as failure:
        s.docker("info")
    assert "synthetic-secret" not in json.dumps(s.safe_failure(failure.value))


def test_untrusted_exception_diagnostic_cannot_export_secrets():
    failure = ValueError("F02_DOCKER_UNAVAILABLE")
    failure.factor02_docker_diagnostic = {"stderr_class": "synthetic-secret"}
    assert "docker_failure" not in s.safe_failure(failure)


def monitor_identity(monkeypatch, config, deadline):
    """Real current immutable identity, bound to this test's finite clock."""
    from scripts import factor02_runtime_contract as contract

    monkeypatch.setattr(contract, "APPROVED_POLICY_SHA256", contract.policy_identity())
    config.update(wave_id="00000000-0000-4000-8000-000000000002",
        run_id="00000000-0000-4000-8000-000000000001", app_id="2"*64, pg_id="3"*64,
        app_image=contract.CANDIDATE_POLICY["APP"], pg_image=contract.CANDIDATE_POLICY["PG"],
        marker="00000000-0000-4000-8000-000000000002", system_identifier="123456789",
        output_name="arm-1.json", source_host_dir=str(Path.cwd()),
        identity_host_dir=str(Path.cwd()/"offline-identity"),
        secret_host_dir=str(Path.cwd()/"offline-secrets"), lease_name="lease.json",
        physical_disks=["4"*64, "4"*64, "5"*64], vhdx=str(Path.cwd()/"offline.vhdx"),
        evidence_host_dir=str(Path.cwd()/"offline-evidence"), pg_volume="offline-only",
        hard_deadline_epoch=deadline)
    return contract.identity_from_config(config)


def test_later_docker_failures_survive_secondary_cleanup_failure(monkeypatch, tmp_path):
    s.open_wave(tmp_path, sample())
    config = dict(arm_index=1, scale="Smoke", run_id="run", app_id="app", pg_id="pg",
                  harness_sha="a"*40, app_image="app-image", pg_image="pg-image")
    expected = monitor_identity(monkeypatch, config, s.time.time()+1799)
    observer = SimpleNamespace(collect=sample, cancel=lambda *a: None, stop=lambda *a: None,
        finished=lambda: False, observer_sql_calls=0, execution_expected=expected)
    monkeypatch.setattr(s, "LiveObservation", lambda *a: observer)
    monkeypatch.setattr(s, "ResourceGuard", lambda *a, **k:
        SimpleNamespace(check=lambda *a, **k: None))
    monkeypatch.setattr(s, "verify_wave_inventory", lambda *a: None)
    monkeypatch.setattr(s.subprocess, "run", lambda *a, **k:
        SimpleNamespace(returncode=1, stdout=b"", stderr=b"synthetic-secret"))
    def observe(*a, **k):
        s.ADMISSION_STAGE.set("CONTAINER_RESOURCES")
        for args in (("top", config["app_id"], "-eo", "rss"),
                     ("exec", config["pg_id"], "psql")):
            with pytest.raises(ValueError):
                s.docker(*args)
        return dict(status="UNCONFIRMED", cleanup="RETAINED")
    monkeypatch.setattr(s, "observe_loop", observe)
    result = monitor_with_arm_timing(config, tmp_path, tmp_path, tmp_path/"supervisor-1.json")
    assert [v["docker_operation"] for v in result["docker_failures"]] == ["top_rss", "exec_psql"]
    assert result["status"] == "UNCONFIRMED" and result["cleanup"] == "RETAINED"
    assert json.loads((tmp_path/"lease.json").read_text())["state"] == "REVOKED"
    assert json.loads((tmp_path/"wave.blocked.json").read_text())["docker_failures"] == (
        result["docker_failures"])


def test_failed_docker_records_effective_shared_deadline(monkeypatch):
    ticks = iter([9., 9., 9.25])
    monkeypatch.setattr(s.time, "monotonic", lambda: next(ticks))
    monkeypatch.setattr(s.subprocess, "run", lambda *a, **k:
        SimpleNamespace(returncode=1, stdout=b"", stderr=b""))
    token = s.DOCKER_DEADLINE.set(10.)
    try:
        with pytest.raises(ValueError) as failure:
            s.docker("info", timeout=15)
    finally:
        s.DOCKER_DEADLINE.reset(token)
    diagnostic = s.safe_failure(failure.value)["docker_failure"]
    assert diagnostic["timeout_ms"] == 1000 and diagnostic["elapsed_ms"] == 250


@pytest.mark.parametrize("stderr,expected", [
    (b"Cannot connect to the Docker daemon", "DAEMON_UNAVAILABLE"),
    (b"Error: Is the Docker daemon running?", "DAEMON_UNAVAILABLE"),
    (b"error during connect: Cannot connect to the Docker daemon at unix:///var/run/docker.sock",
     "DAEMON_UNAVAILABLE"),
    (b"psql: connection to server failed: Connection refused", "OTHER"),
    (b"internal service: connection refused", "OTHER"),
    (b"error during connect: connection refused", "OTHER"),
    (b"psql: error during connect: connection refused", "OTHER"),
    (b"unknown synthetic failure", "OTHER"),
], ids=["docker-daemon", "docker-daemon-question", "explicit-daemon-transport",
        "postgres-refused", "service-refused", "ambiguous-connect", "postgres-connect", "unknown"])
def test_docker_daemon_classification_requires_daemon_context(monkeypatch, stderr, expected):
    import hashlib

    private = (b" password=diag02-password TOKEN=diag02-token "
               b"postgresql://synthetic:secret@invalid/db")
    payload = stderr + private
    calls = []
    def run(*args, **kwargs):
        calls.append((args, kwargs))
        return SimpleNamespace(returncode=125, stdout=private, stderr=payload)
    monkeypatch.setattr(s.subprocess, "run", run)
    token = s.DOCKER_TARGETS.set({"APP": "app", "PG": "pg"})
    try:
        with pytest.raises(ValueError, match="^F02_DOCKER_UNAVAILABLE$") as failure:
            s.docker("exec", "pg", "psql", "--dbname", "synthetic-private-argument")
    finally:
        s.DOCKER_TARGETS.reset(token)
    safe = s.safe_failure(failure.value)
    value = safe["docker_failure"]
    assert safe["error_class"] == "ValueError"
    assert safe["error_code"] == "F02_DOCKER_UNAVAILABLE"
    assert value["stderr_class"] == expected
    assert value["docker_operation"] == "exec_psql" and value["target_role"] == "PG"
    assert value["return_code"] == 125
    assert value["stderr_bytes"] == len(payload)
    assert value["stderr_sha256"] == hashlib.sha256(payload).hexdigest()
    assert value["stdout_bytes"] == len(private)
    assert len(calls) == 1
    serialized = json.dumps(safe)
    for secret in (stderr.decode(), private.decode(), "diag02-password", "diag02-token",
                   "postgresql://", "synthetic-private-argument"):
        assert secret not in serialized


def test_exit_verification_cleanup_failure_preserves_both_docker_diagnostics(monkeypatch, tmp_path):
    import hashlib

    # Freeze this module's clock object, not the global clock used by pytest.
    monkeypatch.setattr(s, "time", SimpleNamespace(
        monotonic=lambda: 1000., time=lambda: 1700000000.))
    initial = sample() | {"sampled": 1000.}
    s.open_wave(tmp_path, initial)
    config = dict(arm_index=1, scale="Smoke", run_id="run", app_id="app", pg_id="pg",
                  harness_sha="a"*40, app_image="app-image", pg_image="pg-image")
    expected = monitor_identity(monkeypatch, config, 1700001799.)
    private = (b" password=diag02-password TOKEN=diag02-token "
               b"postgresql://synthetic:secret@invalid/db")
    first_stderr, second_stderr = b"resource-stderr"+private, b"cleanup-stderr"+private
    events, commands, captured = [], [], []
    def run(command, **kwargs):
        commands.append(command)
        assert command[0] == "docker"
        if command[1:3] == ["top", config["app_id"]]:
            return SimpleNamespace(returncode=125, stdout=private, stderr=first_stderr)
        assert command[1:4] == ["exec", config["pg_id"], "psql"]
        return SimpleNamespace(returncode=126, stdout=private, stderr=second_stderr)
    monkeypatch.setattr(s.subprocess, "run", run)
    def collect():
        if not events:
            events.append("initial-sample")
            return initial
        events.append("resource-failure")
        s.ADMISSION_STAGE.set("CONTAINER_RESOURCES")
        return s.docker("top", config["app_id"], "-eo", "rss")
    def observe(resource, collect_sample, emit, cancel, stop, **kwargs):
        assert isinstance(resource, m.ResourceGuard)  # Original thresholds stay active.
        assert json.loads((tmp_path/"lease.json").read_text())["state"] == "ADMITTED"
        with pytest.raises(ValueError, match="^F02_DOCKER_UNAVAILABLE$") as first:
            collect_sample()
        captured.append(s.safe_failure(first.value)["docker_failure"])
        assert s.DOCKER_FAILURES.get() == captured
        events.append("exit-requires-verification")
        # Branch injection only: production observe_loop remains failure-sticky.
        return dict(status="EXIT_REQUIRES_VERIFICATION", cleanup="NOT_ATTEMPTED")
    def cleanup(deadline, resource):
        events.append("cleanup-entered")
        assert deadline == 2800. and isinstance(resource, m.ResourceGuard)
        revoked = json.loads((tmp_path/"lease.json").read_text())
        assert revoked["state"] == "REVOKED" and revoked["run_id"] == config["run_id"]
        s.ADMISSION_STAGE.set("EXECUTOR_EVIDENCE")
        try:
            s.docker("exec", config["pg_id"], "psql", "synthetic-private-argument")
        except ValueError as second:
            captured.append(s.safe_failure(second)["docker_failure"])
            raise
    observer = SimpleNamespace(collect=collect, cancel=lambda *a: None, stop=lambda *a: None,
        finished=lambda: True, cleanup=cleanup, observer_sql_calls=0,
        execution_expected=expected)
    monkeypatch.setattr(s, "LiveObservation", lambda *a: observer)
    monkeypatch.setattr(s, "verify_wave_inventory", lambda *a: None)
    monkeypatch.setattr(s, "observe_loop", observe)
    result = monitor_with_arm_timing(config, tmp_path, tmp_path, tmp_path/"supervisor-1.json")
    assert events == ["initial-sample", "resource-failure", "exit-requires-verification",
                      "cleanup-entered"]
    assert len(commands) == 2 and len(captured) == 2
    assert result["status"] == "UNCONFIRMED" and result["cleanup"] == "RETAINED"
    assert result["error_class"] == "ValueError" and result["cleanup_seconds"] == 0.
    assert result["docker_failures"] == captured
    assert [(v["docker_operation"], v["target_role"], v["return_code"])
            for v in captured] == [("top_rss", "APP", 125), ("exec_psql", "PG", 126)]
    assert [v["stderr_sha256"] for v in captured] == [
        hashlib.sha256(first_stderr).hexdigest(), hashlib.sha256(second_stderr).hexdigest()]
    lease = json.loads((tmp_path/"lease.json").read_text())
    assert lease["state"] == "REVOKED" and lease["run_id"] == config["run_id"]
    for name in ("supervisor-1.json", "wave.blocked.json"):
        actual = json.loads((tmp_path/name).read_text())
        assert actual == result and actual["docker_failures"] == captured
        for secret in ("diag02-password", "diag02-token", "postgresql://", "resource-stderr",
                       "cleanup-stderr", "synthetic-private-argument"):
            assert secret not in json.dumps(actual)
    assert s.DOCKER_FAILURES.get() is None and s.DOCKER_TARGETS.get() is None
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    with pytest.raises(ValueError, match="F02_WAVE_BLOCKED"):
        monitor_with_arm_timing(config, tmp_path, tmp_path, tmp_path/"supervisor-1.json")
    assert before == {p.name: p.read_bytes() for p in tmp_path.iterdir()}
