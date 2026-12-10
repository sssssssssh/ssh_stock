"""R6 offline contracts only: never import app, SQLAlchemy, settings or a DB driver."""

import ast
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
from itertools import islice
from pathlib import Path

import pytest

from scripts.diagnostics import factor_recovery_r6_contract as c
from scripts.diagnostics import factor_recovery_r6_runner as runner

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def snapshot_store(monkeypatch, tmp_path):
    # These tests use only synthetic rows and a private pytest scratch directory.
    monkeypatch.setattr(runner, "SNAPSHOT_DISK_FLOOR", 0)
    monkeypatch.setattr(runner, "SNAPSHOT_ROOT", tmp_path)
    store = runner.SnapshotStore(tmp_path, "offline.json", "a" * 64)
    monkeypatch.setattr(runner, "ACTIVE_SNAPSHOTS", store)
    return store


def admission(tier="S1"):
    common = dict(id="a"*64, image_id="sha256:"+"b"*64, repo_digest=None, cpu=2,
                  memory=c.MEMORY, host_ports=[], restart="no", root_readonly=True,
                  workspace_readonly=True, secret_readonly=True, evidence_writable=True,
                  network_mode="ssh-stock-factor-recovery-net-20261117-01", name="")
    pg, app = copy.deepcopy(common), copy.deepcopy(common)
    pg["name"] = "ssh-stock-factor-recovery-pg17-20261117-01"
    app.update(id="c"*64, name="ssh-stock-factor-recovery-app-20261117-02",
               network_mode="container:"+pg["id"])
    return dict(tier=tier, head=c.HEAD, marker=c.MARKER, system_identifier=c.SYSTEM_ID,
                network=pg["network_mode"], internal=True, pg=pg, app=app,
                free_disk_bytes=c.DISK_FLOOR, reviewed_previous_tier=None,
                source_sha256={runner.PUBLICATION: "d"*64}, inspect_sha256="e"*64)


@pytest.mark.parametrize("tier,stocks,targets,budget,nominal", [
    ("S1", 50, 20, 900, 13500), ("S2", 150, 60, 1800, 46500),
    ("S3", 752, 120, 3600, 278240), ("S4", 2165, 250, 7200, 1082500),
])
def test_tier_calendar_warmup_and_support_are_explicit(tier, stocks, targets, budget, nominal):
    cfg = c.config(tier)
    days, opens, requested = c.calendar(tier)
    assert len(requested) == targets and cfg["stocks"] == stocks
    assert cfg["nominal_symbol_days"] == nominal and cfg["seconds"] == budget
    warmup = [d for d in opens if days[0] <= d < c.TARGET][-250:]
    assert len(warmup) == 250 and (warmup[0] - days[0]).days == 430
    assert cfg["loaded_symbol_days"] == len(opens)*stocks > nominal
    assert len(opens) == cfg["support_sessions"]+250+targets
    assert len(set(opens)) == len(opens) and all(d.weekday() < 5 for d in opens)
    assert len(days) == (requested[-1] - days[0]).days+1


def test_original_scale_and_formal_gates_are_not_redefined():
    tree = ast.parse((ROOT / "scripts/business_synthetic_dataset.py").read_text())
    old = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
               and any(isinstance(t, ast.Name) and t.id == "SCALES" for t in n.targets))
    assert old == {"S1": 4, "S2": 150, "S3": 752, "S4": 2165}
    assert c.config("S1")["stocks"] != old["S1"]
    assert "minimum_raw_rows=1_000_000" in (ROOT / "scripts/business_capacity_preflight.py"
                                            ).read_text()


def test_deterministic_rows_calendar_null_suspend_gap_and_variation():
    first = list(islice(c.rows("S1", "stock_daily"), 102))
    assert first == list(islice(c.rows("S1", "stock_daily"), 102))
    assert c.digest(first) == c.digest(copy.deepcopy(first))
    assert first[0]["close"] != first[1]["close"]
    assert next(c.rows("S1", "stock_daily_basic"))["turnover_rate"] is None
    suspension = list(c.rows("S1", "stock_suspend_daily"))
    assert len(suspension) == 1 and suspension[0]["suspend_type"] == "S"
    target = c.config("S1")["start"]
    assert any(r["trade_date"] == target for r in c.rows("S1", "stock_daily"))
    assert not any(r["trade_date"] == target for r in c.rows("S1", "stock_daily", "gap"))


def test_fixture_hash_binds_every_table_and_scenario(monkeypatch):
    # Bound this contract test; no full-size dataset generation claimed.
    original = c.rows
    monkeypatch.setattr(c, "rows", lambda *a: islice(original(*a), 2))
    left = c.fixture_identity("S1", "publish")
    assert left == c.fixture_identity("S1", "publish")
    assert set(left["tables"]) == set(c.TABLES)
    assert left["sha256"] != c.fixture_identity("S1", "cancel")["sha256"]
    assert all(len(t["sha256"]) == 64 for t in left["tables"].values())


def test_alternating_pairs_all_rounds_and_no_selective_deletion():
    assert c.schedule("S1") == [(1, "baseline"), (1, "r5"), (2, "r5"),
                                 (2, "baseline"), (3, "baseline"), (3, "r5")]
    assert c.SCENARIOS == ("publish", "cancel", "failure", "gap", "interrupt")


@pytest.mark.parametrize("field,value", [
    ("head", "0"*40), ("marker", "copied"), ("system_identifier", "other"),
    ("internal", False), ("network", "bridge"), ("free_disk_bytes", c.DISK_FLOOR-1),
    ("reviewed_previous_tier", "S1"), ("source_sha256", {}), ("inspect_sha256", "x"),
])
def test_admission_refuses_invalid_identity_before_any_connection(field, value):
    evidence = admission()
    evidence[field] = value
    with pytest.raises(ValueError):
        c.validate_admission(evidence, "S1")


@pytest.mark.parametrize("role,field,value", [
    ("app", "cpu", 4), ("pg", "memory", c.MEMORY+1), ("pg", "host_ports", [5432]),
    ("app", "restart", "always"), ("app", "root_readonly", False),
    ("app", "workspace_readonly", False), ("pg", "secret_readonly", False),
    ("app", "evidence_writable", False), ("app", "network_mode", "bridge"),
    ("app", "name", "ssh-stock-factor-recovery-test"), ("pg", "image_id", "latest"),
])
def test_admission_refuses_resource_network_and_mount_escalation(role, field, value):
    evidence = admission()
    evidence[role][field] = value
    with pytest.raises(ValueError):
        c.validate_admission(evidence, "S1")


def test_valid_admission_and_previous_tier_review():
    c.validate_admission(admission(), "S1")
    value = admission("S2")
    with pytest.raises(ValueError, match="R6_STAGE_REVIEW"):
        c.validate_admission(value, "S2")
    value["reviewed_previous_tier"] = "S1"
    c.validate_admission(value, "S2")
    value["unknown"] = True
    with pytest.raises(ValueError, match="R6_ADMISSION_FIELDS"):
        c.validate_admission(value, "S2")


def test_host_preconnection_fails_before_source_or_secret_access(monkeypatch):
    monkeypatch.setattr(runner, "source_manifest", lambda root: pytest.fail("SOURCE_READ"))
    with pytest.raises(ValueError, match="R6_DOCKER_ONLY"):
        runner.preconnection(admission(), "S1", Path("/workspace"), platform="win32",
                             container=False, cpu="200000 100000", memory=str(c.MEMORY))


def test_cli_host_rejection_precedes_admission_secret_and_runtime(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["r6", "--run", "--tier", "S1", "--admission",
                                     "/run/secrets/pg_password", "--output", "/evidence/r6.json"])
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(Path, "read_bytes", lambda *a: pytest.fail("FORBIDDEN_READ"))
    monkeypatch.setattr(runner, "run_case", lambda *a: pytest.fail("RUNTIME_CALLED"))
    with pytest.raises(ValueError, match="R6_DOCKER_ONLY"):
        runner.main()


def test_changed_source_and_cgroup_fail_closed(monkeypatch):
    monkeypatch.setattr(runner, "source_manifest", lambda root: {})
    with pytest.raises(ValueError, match="R6_SOURCE_CHANGED"):
        runner.preconnection(admission(), "S1", Path("/workspace"), platform="linux",
                             container=True, cpu="200000 100000", memory=str(c.MEMORY))
    with pytest.raises(ValueError, match="R6_CGROUP_LIMITS"):
        runner.preconnection(admission(), "S1", Path("/workspace"), platform="linux",
                             container=True, cpu="max 100000", memory=str(c.MEMORY))


def test_exact_pinned_baseline_to_r5_source_equivalence():
    baseline = subprocess.check_output(["git", "show", c.HEAD+":"+runner.PUBLICATION],
                                       cwd=ROOT, text=True, encoding="utf-8")
    # Historical R5 contract stays verified against its frozen business commit.
    r5_frozen = subprocess.check_output(
        ["git", "show", "4f78d02035c55c33bba5f46cbf16a154c1b2ff87:"+runner.PUBLICATION],
        cwd=ROOT, text=True, encoding="utf-8",
    )
    runner.check_baseline(baseline, r5_frozen)
    with pytest.raises(ValueError, match="R6_BASELINE_NOT_EXACT_R5_DIFF"):
        runner.check_baseline(baseline, r5_frozen+"\nUNRELATED_CHANGE = True\n")
    # Current FACTOR-06 opt-in source must NOT silently pass the historical R5 guard.
    current = (ROOT / runner.PUBLICATION).read_text(encoding="utf-8")
    with pytest.raises(ValueError, match="R6_BASELINE_NOT_EXACT_R5_DIFF"):
        runner.check_baseline(baseline, current)


@pytest.mark.parametrize("old,new", [
    ("c.publication_id = :publication", "c.publication_id >= :publication"),
    ("c.table_name = :table_name", "c.table_name >= :table_name"),
    ("c.row_key = jsonb_build_array({key_sql})", "c.row_key >= jsonb_build_array({key_sql})"),
    ("WHERE {join} OFFSET 0", "WHERE {join}"),
    ("row_key=key", "row_key=_json(key)"),
])
def test_r5_guard_rejects_partial_or_unrelated_lookup_changes(old, new):
    baseline = subprocess.check_output(["git", "show", c.HEAD+":"+runner.PUBLICATION],
                                       cwd=ROOT, text=True, encoding="utf-8")
    current = (ROOT / runner.PUBLICATION).read_text(encoding="utf-8")
    assert old in current
    with pytest.raises(ValueError, match="R6_BASELINE_NOT_EXACT_R5_DIFF"):
        runner.check_baseline(baseline, current.replace(old, new, 1))


def test_candidate_lookup_uses_full_primary_key_equality():
    source = (ROOT / runner.PUBLICATION).read_text(encoding="utf-8")
    source = source.split("    def _lookup_batch(", 1)[1].split("    def _store_batch(", 1)[0]
    assert "c.publication_id = :publication" in source
    assert "c.table_name = :table_name" in source
    assert "c.row_key = jsonb_build_array({key_sql})" in source
    assert "(c.publication_id,c.table_name,c.row_key) >=" not in source
    assert "(c.publication_id,c.table_name,c.row_key) <=" not in source
    assert "ORDER BY c.publication_id" not in source
    assert "WHERE {join} OFFSET 0" in source


def test_normalization_preserves_financial_values_nulls_and_keys():
    row = {"id": 99, "calc_run_id": "random", "adj_close": 1.25, "eligible": False,
           "turnover_rate": None, "trade_date": "2025-01-01", "ts_code": "000001.SZ"}
    cleaned = runner.normalize_row(row)
    assert cleaned == {k: v for k, v in row.items() if k not in {"id", "calc_run_id"}}
    c.compare_outputs(cleaned, copy.deepcopy(cleaned))
    with pytest.raises(ValueError, match="R6_OUTPUT_DIVERGENCE"):
        c.compare_outputs(cleaned, {**cleaned, "adj_close": 1.250000000000001})
    assert runner.normalize_row({"id": 9, "issue_codes": {"id": 7, "job_id": "fact"}}) == {
        "issue_codes": {"id": 7, "job_id": "fact"}}


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -1, True])
def test_metrics_refuse_invalid_measurements(bad):
    metrics = dict(wall_seconds=1, cpu_seconds=1, peak_rss_bytes=100, sql_count=1,
                   sql_seconds=0.1, db_bytes=100, io_read_bytes=0, io_write_bytes=0)
    c.validate_metrics(metrics, 900)
    metrics["wall_seconds"] = bad
    with pytest.raises(ValueError):
        c.validate_metrics(metrics, 900)


def test_metrics_timeout_oom_and_exclusive_evidence():
    metrics = dict(wall_seconds=900, cpu_seconds=1, peak_rss_bytes=c.MEMORY, sql_count=1,
                   sql_seconds=0, db_bytes=1, io_read_bytes=0, io_write_bytes=0)
    with pytest.raises(ValueError, match="R6_BUDGET_EXCEEDED"):
        c.validate_metrics(metrics, 900)
    with tempfile.TemporaryDirectory(prefix="factor-r6-offline-") as directory:
        path = Path(directory) / "evidence.json"
        runner.write_new(path, {"status": "OFFLINE_TEST_ONLY"})
        before = hashlib.sha256(path.read_bytes()).hexdigest()
        with pytest.raises(FileExistsError):
            runner.write_new(path, {})
        assert hashlib.sha256(path.read_bytes()).hexdigest() == before


def test_offline_imports_have_no_app_or_database_side_effects():
    command = [sys.executable, "-B", "-c", "import sys; "
               "import scripts.diagnostics.factor_recovery_r6_runner; "
               "assert not any(x in sys.modules for x in "
               "('app','sqlalchemy','psycopg','dotenv'))"]
    assert subprocess.run(command, cwd=ROOT, check=False).returncode == 0


@pytest.mark.parametrize("mutation", ["alive", "wrong_pid", "wrong_exit", "foreign_db", "token"])
def test_interrupted_recovery_requires_owned_real_exit_proof(mutation):
    proof = dict(exit_code=86, owned_pid=1234, claim=dict(
        database="r6_"+"a"*32+"_test", job_id="00000000-0000-0000-0000-000000000001",
        token="00000000-0000-0000-0000-000000000002", worker="r6-synthetic", pid=1234, before={}))
    c.validate_exit(proof, False)
    if mutation == "wrong_pid":
        proof["owned_pid"] = 999
    elif mutation == "wrong_exit":
        proof["exit_code"] = 0
    elif mutation == "foreign_db":
        proof["claim"]["database"] = "ssh_stock_recovery_test"
    elif mutation == "token":
        proof["claim"]["token"] = "invalid"
    with pytest.raises(ValueError):
        c.validate_exit(proof, mutation == "alive")


@pytest.mark.parametrize("field", ["output", "fixture", "candidate_snapshots", "calls", "jobs"])
def test_pairs_refuse_any_financial_fixture_candidate_or_lifecycle_divergence(field):
    baseline = dict(status="PASS_DIAGNOSTIC_ONLY", output={"factors": [1.25, None]},
                    fixture={"sha256": "a"*64}, candidate_snapshots=[{"rows": 500}],
                    calls={"factor": 1, "store": 2}, jobs=[{"status": "SUCCESS"}])
    current = copy.deepcopy(baseline)
    runner.verify_pair(baseline, current)
    current[field] = [{"diverged": True}] if field == "jobs" else {"diverged": True}
    with pytest.raises(ValueError, match="R6_OUTPUT_DIVERGENCE"):
        runner.verify_pair(baseline, current)


def test_incomplete_pair_cannot_be_accepted_as_empty_success():
    with pytest.raises(ValueError, match="R6_INCOMPLETE_PAIR"):
        runner.verify_pair({"status": "INCOMPLETE"}, {"status": "INCOMPLETE"})


def test_cancel_injection_uses_primary_session_without_commit(monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace
    from uuid import UUID

    from sqlalchemy.dialects import postgresql

    monkeypatch.syspath_prepend(str(ROOT / "backend"))
    job = SimpleNamespace(id=UUID(int=1), worker_id="r6-synthetic", execution_token=UUID(int=2))
    statements = []

    class PrimarySession:
        no_autoflush = nullcontext()

        def execute(self, statement):
            statements.append(statement)
            return SimpleNamespace(rowcount=1)

        def commit(self):
            pytest.fail("cancellation injection must not commit the primary transaction")

    runner.inject_cancel_in_primary(PrimarySession(), job)
    assert len(statements) == 2
    assert str(statements[0]) == "SET LOCAL lock_timeout = '1s'"
    compiled = statements[1].compile(dialect=postgresql.dialect())
    assert "UPDATE job_run SET cancel_requested=" in str(compiled)
    assert {"job_run.id", "job_run.status", "job_run.worker_id",
            "job_run.execution_token"} <= {
                str(clause.left) for clause in statements[1]._where_criteria}
    assert set(compiled.params.values()) == {True, job.id, "RUNNING", job.worker_id,
                                             job.execution_token}
    assert statements[1].get_execution_options()["synchronize_session"] is False


def test_cancel_injection_rejects_stale_or_missing_owner(monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace
    from uuid import UUID

    monkeypatch.syspath_prepend(str(ROOT / "backend"))
    job = SimpleNamespace(id=UUID(int=1), worker_id="r6-synthetic", execution_token=UUID(int=2))

    class PrimarySession:
        no_autoflush = nullcontext()

        def execute(self, statement):
            return SimpleNamespace(rowcount=0)

    with pytest.raises(ValueError, match="R6_CANCEL_IDENTITY_CHANGED"):
        runner.inject_cancel_in_primary(PrimarySession(), job)


def test_cancel_injection_propagates_lock_failure_without_commit(monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace
    from uuid import UUID

    monkeypatch.syspath_prepend(str(ROOT / "backend"))
    job = SimpleNamespace(id=UUID(int=1), worker_id="r6-synthetic", execution_token=UUID(int=2))
    error = RuntimeError("synthetic lock timeout")

    class PrimarySession:
        no_autoflush = nullcontext()
        calls = 0

        def execute(self, statement):
            self.calls += 1
            if self.calls == 2:
                raise error

        def commit(self):
            pytest.fail("failed cancellation injection must not commit")

    with pytest.raises(RuntimeError) as caught:
        runner.inject_cancel_in_primary(PrimarySession(), job)
    assert caught.value is error


def test_cancel_finish_hook_never_opens_a_second_writing_session():
    tree = ast.parse((ROOT / "scripts/diagnostics/factor_recovery_r6_runner.py").read_text(
        encoding="utf-8"))
    execute = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                   and node.name == "execute")
    finish = next(node for node in execute.body if isinstance(node, ast.FunctionDef)
                  and node.name == "finish")
    cancel = next(node for node in ast.walk(finish) if isinstance(node, ast.If)
                  and isinstance(node.test, ast.Compare)
                  and isinstance(node.test.left, ast.Name) and node.test.left.id == "scenario"
                  and isinstance(node.test.comparators[0], ast.Constant)
                  and node.test.comparators[0].value == "cancel")
    assert len(cancel.body) == 1 and isinstance(cancel.body[0], ast.Expr)
    call = cancel.body[0].value
    assert isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
    assert call.func.id == "inject_cancel_in_primary"
    assert [arg.id for arg in call.args] == ["db", "job"]


def test_publication_owner_cancel_check_and_worker_rollback_remain_intact():
    publication = ast.parse((ROOT / "backend/app/services/data_publication.py").read_text(
        encoding="utf-8"))
    finish = next(node for node in publication.body if isinstance(node, ast.FunctionDef)
                  and node.name == "finish_publication")
    owner = next(node for node in finish.body if isinstance(node, ast.Assign)
                 and any(isinstance(target, ast.Name) and target.id == "owner"
                         for target in node.targets))
    assert any(isinstance(node, ast.Attribute) and node.attr == "with_for_update"
               for node in ast.walk(owner))
    assert any(isinstance(node, ast.keyword) and node.arg == "populate_existing"
               and isinstance(node.value, ast.Constant) and node.value.value is True
               for node in ast.walk(owner))
    cancel = next(node for node in finish.body if isinstance(node, ast.If)
                  and isinstance(node.test, ast.Attribute) and node.test.attr == "cancel_requested")
    assert finish.body.index(owner) < finish.body.index(cancel)
    assert any(isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call)
               and isinstance(node.exc.func, ast.Name) and node.exc.func.id == "JobCancelled"
               for node in ast.walk(cancel))

    worker = ast.parse((ROOT / "backend/app/services/job_worker.py").read_text(encoding="utf-8"))
    execute_job = next(node for node in worker.body if isinstance(node, ast.FunctionDef)
                       and node.name == "execute_claimed_job")
    handler = next(node for node in ast.walk(execute_job) if isinstance(node, ast.ExceptHandler)
                   and isinstance(node.type, ast.Name) and node.type.id == "JobCancelled")
    assert isinstance(handler.body[0], ast.Expr)
    assert ast.unparse(handler.body[0]) == "db.rollback()"
    assert any(isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
               and node.func.id == "_finish_data_cancellation" for node in ast.walk(handler))


def owned_fixture():
    base = {"databases": ["ssh_stock_recovery_test"], "counts": {"factor": 0, "active": 0}}
    name = "r6_" + "1" * 32 + "_test"
    intent = runner.new_intent(name, admission(), "S1", "r5", "interrupt", base,
                               token="00000000000040008000000000000002")
    prepared = dict(status="PASS_DIAGNOSTIC_ONLY", database_cleanup="PENDING_GROUP_VALIDATION",
                    intent_sha256=c.digest(intent), database=name, tier="S1", version="r5",
                    scenario="interrupt", metrics={"db_bytes": 42})
    marker = {**runner.marker_value(intent), "current_database": name,
              "current_role": runner.OWNER_ROLE, "oid": 17}
    prepared["creation_proof"] = runner.creation_proof(intent, marker)
    return intent, prepared, marker


class FakeCleanupBackend:
    def __init__(self, intent, marker):
        self.intent, self.record = intent, marker
        self.inventory = sorted([*intent["base_before"]["databases"], intent["database"]])
        self.counts = dict(intent["base_before"]["counts"])
        self.active = 0
        self.prepared = 0
        self.identity = (marker["oid"], runner.OWNER_ROLE)
        self.size = 42
        self.drops = []

    def marker(self, name):
        assert name == self.intent["database"]
        return self.record

    def audit(self):
        return {"databases": list(self.inventory), "counts": dict(self.counts)}

    def sessions(self, name):
        assert name == self.intent["database"]
        return self.active

    def prepared_transactions(self, name):
        assert name == self.intent["database"]
        return self.prepared

    def database_identity(self, name):
        assert name == self.intent["database"]
        return self.identity

    def database_size(self, name):
        assert name == self.intent["database"]
        return self.size

    def drop(self, name, oid, role):
        self.drops.append((name, oid, role))
        self.inventory.remove(name)

    def pre_drop(self, proof):
        self.pre_drop_proof = proof


def test_owned_intent_uses_fresh_token_and_rejects_preexisting_db():
    intent, _, _ = owned_fixture()
    base = intent["base_before"]
    one = runner.new_intent(intent["database"], admission(), "S1", "r5", "interrupt", base)
    two = runner.new_intent(intent["database"], admission(), "S1", "r5", "interrupt", base)
    assert one["owner_token"] != two["owner_token"]
    assert len(one["owner_token"]) == len(two["owner_token"]) == 32
    existing = {**base, "databases": [*base["databases"], intent["database"]]}
    with pytest.raises(runner.LifecycleError):
        runner.new_intent(intent["database"], admission(), "S1", "r5", "interrupt", existing)


@pytest.mark.parametrize("field,value", [
    ("database", "ssh_stock_recovery_test"), ("owner_token", "bad"),
    ("owner_token", "2" * 32), ("head", "0" * 40),
    ("marker", "wrong"), ("admission_sha256", "0" * 64), ("owner_role", "postgres"),
    ("tier", "S2"), ("scenario", "cancel"), ("version", "baseline"),
])
def test_owned_intent_rejects_identity_and_token_tampering(field, value):
    intent, _, _ = owned_fixture()
    name = intent["database"]
    intent[field] = value
    with pytest.raises(runner.LifecycleError):
        runner.validate_intent(intent, name, admission(), "S1", "r5", "interrupt")


@pytest.mark.parametrize("field", ["database", "owner_token", "head", "marker", "owner_role",
                                    "current_database", "current_role", "oid"])
def test_wrong_marker_value_never_drops_database(field):
    intent, prepared, marker = owned_fixture()
    marker[field] = 0 if field == "oid" else "wrong"
    backend = FakeCleanupBackend(intent, {**marker, "oid": marker["oid"] or 17})
    backend.record = marker
    with pytest.raises(runner.LifecycleError):
        runner.cleanup_owned_database(intent, prepared, admission(), backend)
    assert backend.drops == [] and intent["database"] in backend.inventory


def test_missing_marker_never_drops_database():
    intent, prepared, marker = owned_fixture()
    backend = FakeCleanupBackend(intent, marker)
    backend.record = None
    with pytest.raises(runner.LifecycleError, match="R6_MARKER_MISSING"):
        runner.cleanup_owned_database(intent, prepared, admission(), backend)
    assert backend.drops == []


@pytest.mark.parametrize("failure,code", [
    ("sessions", "R6_ACTIVE_SESSIONS"), ("prepared", "R6_PREPARED_TRANSACTIONS"),
    ("identity", "R6_DATABASE_IDENTITY_CHANGED"), ("inventory", "R6_PRE_DROP_AUDIT_MISMATCH"),
    ("counts", "R6_PRE_DROP_AUDIT_MISMATCH"), ("not_ready", "R6_CLEANUP_NOT_READY"),
    ("size", "R6_DATABASE_SIZE"),
    ("intent_hash", "R6_CLEANUP_NOT_READY"), ("missing_metrics", "R6_CLEANUP_NOT_READY"),
])
def test_cleanup_refuses_uncertain_owner_or_incomplete_case(failure, code):
    intent, prepared, marker = owned_fixture()
    backend = FakeCleanupBackend(intent, marker)
    if failure == "sessions":
        backend.active = 1
    elif failure == "prepared":
        backend.prepared = 1
    elif failure == "identity":
        backend.identity = (99, runner.OWNER_ROLE)
    elif failure == "inventory":
        backend.inventory.append("unrelated_test")
    elif failure == "counts":
        backend.counts["active"] = 1
    elif failure == "size":
        backend.size = None
    elif failure == "not_ready":
        prepared["status"] = "FAILED"
    elif failure == "intent_hash":
        prepared["intent_sha256"] = "0" * 64
    else:
        del prepared["metrics"]
    with pytest.raises(runner.LifecycleError, match=code):
        runner.cleanup_owned_database(intent, prepared, admission(), backend)
    assert backend.drops == [] and intent["database"] in backend.inventory


def test_successful_cleanup_binds_marker_restores_inventory_and_rejects_repeat():
    intent, prepared, marker = owned_fixture()
    backend = FakeCleanupBackend(intent, marker)
    result = runner.cleanup_owned_database(intent, prepared, admission(), backend)
    assert backend.drops == [(intent["database"], 17, runner.OWNER_ROLE)]
    assert result["database_cleanup"] == "DROPPED_VERIFIED"
    assert result["after"] == intent["base_before"]
    assert result["db_bytes_before_drop"] == 42
    assert result["marker_proof_sha256"] == c.digest(marker)
    assert result["owner_token_sha256"] == hashlib.sha256(
        intent["owner_token"].encode()).hexdigest()
    runner.require_cleanup_result(result, intent)
    with pytest.raises(runner.LifecycleError):
        runner.cleanup_owned_database(intent, prepared, admission(), backend)
    assert len(backend.drops) == 1


def test_ambiguous_drop_failure_does_not_retry_or_claim_retained():
    intent, prepared, marker = owned_fixture()
    backend = FakeCleanupBackend(intent, marker)
    attempts = []

    def failure(*args):
        attempts.append(args)
        raise ConnectionError("private database failure")

    backend.drop = failure
    with pytest.raises(runner.LifecycleError, match="R6_DROP_OUTCOME_UNKNOWN") as caught:
        runner.cleanup_owned_database(intent, prepared, admission(), backend)
    assert "private" not in str(caught.value) and len(attempts) == 1


def test_create_failure_never_attempts_cleanup_or_broad_sql():
    intent, _, _ = owned_fixture()
    statements = []

    class Connection:
        def execute(self, statement):
            statements.append(str(statement))
            raise RuntimeError("synthetic CREATE failure")

    with pytest.raises(RuntimeError, match="synthetic CREATE failure"):
        runner.create_owned_database(Connection(), intent)
    assert statements == [f'CREATE DATABASE "{intent["database"]}"']
    assert "DROP" not in statements[0]


def test_marker_initialization_is_parameterized_and_guards_mutation():
    from contextlib import nullcontext

    intent, _, _ = owned_fixture()
    statements = []

    class Connection:
        def execute(self, statement, parameters=None):
            statements.append((str(statement), parameters))

    class Engine:
        def begin(self):
            return nullcontext(Connection())

    runner.initialize_owner_marker(Engine(), intent)
    assert len(statements) == 5
    assert statements[1][1] == runner.marker_value(intent)
    assert intent["owner_token"] not in statements[1][0]
    assert "BEFORE UPDATE OR DELETE" in statements[3][0]
    assert "BEFORE TRUNCATE" in statements[4][0]


def test_recovery_reuses_original_token_and_refuses_different_owner():
    intent, _, marker = owned_fixture()
    proof = runner.creation_proof(intent, marker)
    audit = {"databases": sorted([*intent["base_before"]["databases"], intent["database"]]),
             "counts": intent["base_before"]["counts"]}
    recovery = {"claim": {"database": intent["database"]}}
    original = copy.deepcopy(intent)
    runner.validate_recovery_intent(intent, recovery, admission(), "S1", "r5", "interrupt",
                                    audit, marker, proof)
    assert intent == original
    marker["owner_token"] = "3" * 32
    with pytest.raises(runner.LifecycleError, match="R6_MARKER_MISMATCH"):
        runner.validate_recovery_intent(intent, recovery, admission(), "S1", "r5", "interrupt",
                                        audit, marker, proof)


def test_recovery_rejects_foreign_claim_and_inventory_drift():
    intent, _, marker = owned_fixture()
    proof = runner.creation_proof(intent, marker)
    audit = {"databases": [*intent["base_before"]["databases"], intent["database"]],
             "counts": intent["base_before"]["counts"]}
    with pytest.raises(runner.LifecycleError):
        runner.validate_recovery_intent(intent, {"claim": {"database": "other_test"}}, admission(),
                                        "S1", "r5", "interrupt", audit, marker, proof)
    audit["databases"].append("unexpected_test")
    with pytest.raises(runner.LifecycleError, match="R6_RECOVERY_AUDIT"):
        runner.validate_recovery_intent(intent, {"claim": {"database": intent["database"]}},
                                        admission(), "S1", "r5", "interrupt", audit, marker, proof)


def test_parent_rejects_pending_failed_or_wrong_owner_cleanup():
    intent, _, _ = owned_fixture()
    for result in ({}, {"database_cleanup": "RETAINED_FOR_REVIEW"},
                   {"database_cleanup": "DROPPED_VERIFIED", "database": "other_test",
                    "owner_token_sha256": "0" * 64}):
        with pytest.raises(runner.LifecycleError, match="R6_CLEANUP_NOT_VERIFIED"):
            runner.require_cleanup_result(result, intent)


def test_no_force_or_broad_database_drop_or_session_termination():
    source = (ROOT / "scripts/diagnostics/factor_recovery_r6_runner.py").read_text(encoding="utf-8")
    assert "pg_terminate_backend" not in source
    assert "DROP DATABASE IF EXISTS" not in source
    assert "DROP DATABASE WITH (FORCE)" not in source
    tree = ast.parse(source)
    drops = [node for node in ast.walk(tree) if isinstance(node, ast.JoinedStr)
             and any(isinstance(part, ast.Constant) and "DROP DATABASE" in str(part.value)
                     for part in node.values)]
    assert len(drops) == 1 and ast.unparse(drops[0]) == "f'DROP DATABASE \"{name}\"'"


def test_missing_marker_table_preserves_owned_database():
    intent, prepared, marker = owned_fixture()
    backend = FakeCleanupBackend(intent, marker)

    def unavailable(name):
        raise RuntimeError("private connection data")

    backend.marker = unavailable
    with pytest.raises(runner.LifecycleError, match="R6_MARKER_UNAVAILABLE") as caught:
        runner.cleanup_owned_database(intent, prepared, admission(), backend)
    assert "private" not in str(caught.value) and backend.drops == []


def test_post_drop_audit_failure_is_reported_unknown_without_retry():
    intent, prepared, marker = owned_fixture()
    backend = FakeCleanupBackend(intent, marker)
    original = backend.drop

    def drop_with_inventory_drift(*args):
        original(*args)
        backend.inventory.append("unexpected_test")

    backend.drop = drop_with_inventory_drift
    with pytest.raises(runner.LifecycleError, match="R6_POST_DROP_UNVERIFIED"):
        runner.cleanup_owned_database(intent, prepared, admission(), backend)
    assert len(backend.drops) == 1


def build_group(directory):
    output = Path(directory) / "r6.json"
    inventory = ["ssh_stock_recovery_test"]
    counts = {"factor": 0, "active": 0}
    records = []
    for index, (round_, version, scenario) in enumerate(
        ((r, v, s) for r, v in c.schedule("S1")
         for s in (c.SCENARIOS if r == 1 else ("publish",))), 1,
    ):
        name = "r6_" + f"{index:032x}" + "_test"
        intent = runner.new_intent(name, admission(), "S1", version, scenario,
            {"databases": sorted(inventory), "counts": counts},
            token=f"00000000000040008000{index+100:012x}")
        target = output.with_name(output.stem+f"_{round_}_{version}_{scenario}.json")
        terminal = {"gap": [("FAILED", "ABORTED")],
                    "publish": [("SUCCESS", "PUBLISHED")] * 3,
                    "cancel": [("SUCCESS", "PUBLISHED"), ("CANCELLED", "ABORTED"),
                               ("SUCCESS", "PUBLISHED")],
                    "failure": [("SUCCESS", "PUBLISHED"), ("FAILED", "ABORTED"),
                                ("SUCCESS", "PUBLISHED")],
                    "interrupt": [("SUCCESS", "PUBLISHED")]}[scenario]
        prepared = dict(status="PASS_DIAGNOSTIC_ONLY", database_cleanup="PENDING_GROUP_VALIDATION",
            intent_sha256=c.digest(intent), database=name, tier="S1", version=version,
            scenario=scenario, metrics=dict(wall_seconds=1, cpu_seconds=1, peak_rss_bytes=1,
                sql_count=1, sql_seconds=1, db_bytes=42, io_read_bytes=0, io_write_bytes=0),
            output={"stock_factor_daily": [] if scenario == "gap" else [scenario]},
            fixture={"scenario": scenario}, candidate_snapshots=[] if scenario == "gap"
                else [{"rows": 1}] * 3, calls={"factor": 1, "store": 1},
            jobs=[dict(status=status, publication=publication, token_matches=True, active_jobs=0)
                  for status, publication in terminal])
        marker = {**runner.marker_value(intent), "current_database": name,
                  "current_role": runner.OWNER_ROLE, "oid": 17}
        proof = runner.creation_proof(intent, marker)
        runner.write_new(target.with_suffix(".creation.json"), proof)
        prepared["creation_proof_sha256"] = c.digest(proof)
        if scenario == "interrupt":
            prepared["recovery"] = "OWNED_LOCAL_EXIT_ATOMIC_ABORT_AND_REPEAT_VERIFIED"
            prepared["calls"]["before_publication"] = 1
            output_hash = c.digest(prepared["output"])
            prepared["recovery_probe"] = dict(job_count=1, interrupted_status="FAILED",
                interrupted_publication="ABORTED", repeat_reconciliation="ALREADY_RECONCILED",
                before_sha256=output_hash, after_sha256=output_hash)
            claim = dict(database=name, job_id="00000000-0000-0000-0000-000000000001",
                         token="00000000-0000-0000-0000-000000000002", worker="r6-synthetic",
                         pid=2147483647, before=prepared["output"])
            prepared["jobs"][0]["job_id"] = "00000000-0000-0000-0000-000000000003"
            runner.write_new(target.with_suffix(".interrupt.json"), claim)
            runner.write_new(target.with_suffix(".exit.json"),
                             dict(claim=claim, exit_code=86, owned_pid=claim["pid"]))
        runner.write_new(target.with_suffix(".intent.json"), intent)
        runner.write_new(target, prepared)
        fixture_phases(target, admission(), "S1", version, scenario)
        records.append(dict(round=round_, version=version, scenario=scenario,
                            artifact=target.name,
                            total_run_wall_seconds=1,
                            phases=runner.case_phase_report(target, admission(), "S1",
                                                           version, scenario),
                            sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
        inventory.append(name)
    return output, records, sorted(inventory)


def fixture_phases(target, admitted, tier, version, scenario):
    for attempt in (("initial", "recovery") if scenario == "interrupt" else ("initial",)):
        identity = runner.phase_identity(target, admitted, tier, version, scenario, attempt)
        diagnostics = runner.PhaseDiagnostics(target, identity, attempt)
        for phase in ("bootstrap", "owned_database", "migration", "fixture",
                      "recovery" if attempt == "recovery" else "seed"):
            with diagnostics.phase(phase):
                pass
        if scenario == "interrupt" and attempt == "initial":
            diagnostics.emit("workload", "BEGIN")
            # Historical writer: first BEGIN=0, completed END=1, next BEGIN=1.
            with diagnostics.phase("worker_job"):
                diagnostics.counts["job_count"] = 1
            diagnostics.emit("worker_job", "BEGIN")
            diagnostics.counts["job_count"] = 2
            diagnostics.emit("publication", "BEGIN")
        else:
            with diagnostics.phase("workload"), diagnostics.phase("worker_job"):
                diagnostics.counts["job_count"] = 1
            with diagnostics.phase("result_verification"):
                pass


def test_group_preflights_all_14_cases_and_cleans_only_in_reverse_order():
    with tempfile.TemporaryDirectory(prefix="factor-r6-lifecycle-") as directory:
        output, records, inventory = build_group(directory)
        group = runner.verified_group(output, admission(), "S1", records)
        assert len(group) == 14

        class Backend:
            def __init__(self):
                self.inventory = inventory
                self.intents = {intent["database"]: intent for _, intent, _ in group}
                self.drops = []

            def marker(self, name):
                return {**runner.marker_value(self.intents[name]), "current_database": name,
                        "current_role": runner.OWNER_ROLE, "oid": 17}

            def audit(self):
                return {"databases": list(self.inventory), "counts": {"factor": 0, "active": 0}}

            def sessions(self, name):
                return 0

            def prepared_transactions(self, name):
                return 0

            def database_identity(self, name):
                return 17, runner.OWNER_ROLE

            def database_size(self, name):
                return 42

            def drop(self, name, oid, role):
                self.drops.append(name)
                self.inventory.remove(name)

            def pre_drop(self, proof):
                runner.write_new(self.pre_drop_path, proof)

        backend = Backend()
        reports = runner.cleanup_group(group, admission(), backend)
        assert backend.drops == [intent["database"] for _, intent, _ in reversed(group)]
        assert len(reports) == 14 and all(
            report["database_cleanup"] == "DROPPED_VERIFIED" for report in reports)
        assert backend.inventory == ["ssh_stock_recovery_test"]
        with pytest.raises(runner.LifecycleError, match="R6_CLEANUP_EVIDENCE_EXISTS"):
            runner.verified_group(output, admission(), "S1", records)


@pytest.mark.parametrize("fault", ["missing", "hash", "divergence", "metrics", "cleanup_exists",
                                   "forged_success", "bad_recovery_proof"])
def test_group_refuses_incomplete_or_divergent_cases_before_cleanup(fault):
    with tempfile.TemporaryDirectory(prefix="factor-r6-group-") as directory:
        output, records, _ = build_group(directory)
        if fault == "missing":
            records.pop()
        elif fault == "hash":
            records[-1]["sha256"] = "0" * 64
        elif fault == "cleanup_exists":
            target = output.with_name(records[-1]["artifact"])
            runner.write_new(target.with_suffix(".cleanup.json"), {"preexisting": True})
        elif fault == "bad_recovery_proof":
            record = next(row for row in records if row["scenario"] == "interrupt")
            target = output.with_name(record["artifact"])
            target.with_suffix(".exit.json").write_bytes(b"{}")
        else:
            # Edit only our own temp fixture, preserving its expected immutable hash contract.
            target = output.with_name(records[-1]["artifact"])
            value = json.loads(target.read_bytes())
            if fault == "divergence":
                value["output"] = {"stock_factor_daily": ["DIFFERENT"]}
            elif fault == "forged_success":
                value["jobs"] = []
            else:
                value["metrics"] = {}
            target.write_bytes(c.canonical(value)+b"\n")
            records[-1]["sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
        with pytest.raises(runner.LifecycleError):
            runner.verified_group(output, admission(), "S1", records)
        assert not any(Path(directory).glob("*.cleanup.json")) or fault == "cleanup_exists"


def test_cleanup_group_marker_failure_records_blocked_and_stops_without_any_drop():
    with tempfile.TemporaryDirectory(prefix="factor-r6-blocked-") as directory:
        output, records, _ = build_group(directory)
        group = runner.verified_group(output, admission(), "S1", records)
        last_target, last_intent, _ = group[-1]
        _, _, marker = owned_fixture()

        class Backend(FakeCleanupBackend):
            def marker(self, name):
                intent = next(value for _, value, _ in group if value["database"] == name)
                value = {**runner.marker_value(intent), "current_database": name,
                         "current_role": runner.OWNER_ROLE, "oid": 17}
                return ({**value, "owner_token": "f" * 32}
                        if name == last_intent["database"] else value)

            def sessions(self, name):
                return 0

            def prepared_transactions(self, name):
                return 0

            def database_identity(self, name):
                return 17, runner.OWNER_ROLE

            def database_size(self, name):
                return 42

        backend = Backend(last_intent, marker)
        with pytest.raises(runner.LifecycleError, match="R6_MARKER_MISMATCH"):
            runner.cleanup_group(group, admission(), backend)
        assert not last_target.with_suffix(".cleanup.json").exists()
        assert backend.drops == []
        assert not list(Path(directory).glob("*.cleanup.json"))


@pytest.mark.parametrize("state", ["no_intent", "intent_only", "invalid_json", "failed_case"])
def test_parent_failure_evidence_is_conservative_and_retains_ownership(state):
    with tempfile.TemporaryDirectory(prefix="factor-r6-failure-") as directory:
        target = Path(directory) / "case.json"
        if state != "no_intent":
            runner.write_new(target.with_suffix(".intent.json"), {"database": "fixture"})
        if state == "invalid_json":
            target.write_bytes(b"not-json")
        elif state == "failed_case":
            runner.write_new(target, {"database_cleanup": "RETAINED_FOR_REVIEW",
                                      "failure_code": "R6_CASE_FAILED"})
        result = runner.failed_case_details(target, "R6_CHILD_FAILED")
        assert result["database_cleanup"] == {
            "no_intent": "NOT_CREATED", "intent_only": "CLEANUP_BLOCKED",
            "invalid_json": "CLEANUP_BLOCKED", "failed_case": "RETAINED_FOR_REVIEW"}[state]
        assert result["intent"] == (None if state == "no_intent" else "case.intent.json")
        assert result["error_code"] == ("R6_CASE_FAILED" if state == "failed_case"
                                         else "R6_CHILD_FAILED")


def test_marker_is_created_before_migration_and_recovery_reuses_original_intent():
    source = (ROOT / "scripts/diagnostics/factor_recovery_r6_runner.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    case = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                and node.name == "run_case")
    calls = [node for node in ast.walk(case) if isinstance(node, ast.Call)]

    def line(name):
        return min(node.lineno for node in calls if isinstance(node.func, ast.Name)
                   and node.func.id == name)

    assert line("write_new") < line("create_owned_database") < line("initialize_owner_marker")
    assert line("initialize_owner_marker") < line("read_owner_marker") < line("recover_owned_child")
    assert line("validate_recovery_intent") < line("recover_owned_child")
    assert line("read_owner_marker") < min(node.lineno for node in calls
        if isinstance(node.func, ast.Attribute) and node.func.attr == "upgrade")
    new_intent = next(node for node in calls if isinstance(node.func, ast.Name)
                      and node.func.id == "new_intent")
    guarded = [node for node in ast.walk(case) if isinstance(node, ast.If)
               and ast.unparse(node.test) == "recovery is None"]
    assert any(new_intent in list(ast.walk(node)) for node in guarded)


def test_real_backend_rechecks_sessions_immediately_before_exact_drop():
    from contextlib import nullcontext
    from types import SimpleNamespace

    intent, _, _ = owned_fixture()
    statements = []

    class Connection:
        def execute(self, statement, parameters=None):
            statements.append((str(statement), parameters))
            return SimpleNamespace(one_or_none=lambda: (17, runner.OWNER_ROLE))

        def scalar(self, statement, parameters=None):
            statements.append((str(statement), parameters))
            return 1

    admin = SimpleNamespace(connect=lambda: nullcontext(Connection()))
    backend = runner.DatabaseCleanupBackend(admin, None)
    with pytest.raises(runner.LifecycleError, match="R6_ACTIVE_SESSIONS"):
        backend.drop(intent["database"], 17, runner.OWNER_ROLE)
    assert not any("DROP DATABASE" in sql for sql, _ in statements)
    with pytest.raises(runner.LifecycleError, match="R6_OWNED_DB_NAME"):
        backend.drop('r6_"; DROP DATABASE other; --_test', 17, runner.OWNER_ROLE)


def test_marker_read_requires_exactly_one_row_without_any_mutation():
    from contextlib import nullcontext
    from types import SimpleNamespace

    intent, _, marker = owned_fixture()
    statements = []
    data = [marker]

    class Connection:
        def execute(self, statement):
            statements.append(str(statement))
            return SimpleNamespace(mappings=lambda: SimpleNamespace(all=lambda: list(data)))

    engine = SimpleNamespace(connect=lambda: nullcontext(Connection()))
    assert runner.read_owner_marker(engine) == marker
    runner.verify_marker(intent, runner.read_owner_marker(engine))
    assert all(sql.lstrip().startswith("SELECT ") for sql in statements)
    for count in (0, 2):
        data[:] = [marker] * count
        with pytest.raises(runner.LifecycleError, match="R6_MARKER_MISSING"):
            runner.read_owner_marker(engine)


def test_real_backend_only_drops_exact_validated_name_with_no_force():
    from contextlib import nullcontext
    from types import SimpleNamespace

    intent, _, _ = owned_fixture()
    statements = []

    class Connection:
        def execute(self, statement, parameters=None):
            statements.append((str(statement), parameters))
            return SimpleNamespace(one_or_none=lambda: (17, runner.OWNER_ROLE))

        def scalar(self, statement, parameters=None):
            statements.append((str(statement), parameters))
            return 0

    admin = SimpleNamespace(connect=lambda: nullcontext(Connection()))
    backend = runner.DatabaseCleanupBackend(admin, None)
    backend.drop(intent["database"], 17, runner.OWNER_ROLE)
    drops = [sql for sql, _ in statements if sql.startswith("DROP DATABASE")]
    assert drops == [f'DROP DATABASE "{intent["database"]}"']
    assert all("pg_terminate_backend" not in sql for sql, _ in statements)


def test_cleanup_group_rechecks_all_databases_before_first_drop():
    with tempfile.TemporaryDirectory(prefix="factor-r6-session-") as directory:
        output, records, _ = build_group(directory)
        group = runner.verified_group(output, admission(), "S1", records)
        last = group[-1][1]
        _, _, marker = owned_fixture()

        class Backend(FakeCleanupBackend):
            def marker(self, name):
                intent = next(value for _, value, _ in group if value["database"] == name)
                return {**runner.marker_value(intent), "current_database": name,
                        "current_role": runner.OWNER_ROLE, "oid": 17}

            def sessions(self, name):
                return 1 if name == last["database"] else 0

            def prepared_transactions(self, name):
                return 0

            def database_identity(self, name):
                return 17, runner.OWNER_ROLE

            def database_size(self, name):
                return 42

        backend = Backend(last, marker)
        with pytest.raises(runner.LifecycleError, match="R6_ACTIVE_SESSIONS"):
            runner.cleanup_group(group, admission(), backend)
        assert backend.drops == []
        assert not list(Path(directory).glob("*.cleanup.json"))


def test_incomplete_group_is_rejected_before_secret_or_connection_access(monkeypatch):
    with tempfile.TemporaryDirectory(prefix="factor-r6-incomplete-") as directory:
        output, records, _ = build_group(directory)
        monkeypatch.setattr(Path, "read_text", lambda *args, **kwargs: pytest.fail("SECRET_READ"))
        with pytest.raises(runner.LifecycleError, match="R6_INCOMPLETE_GROUP"):
            runner.cleanup_successful_group(output, admission(), "S1", records[:-1])


def test_group_rejects_inventory_chain_drift_before_any_cleanup():
    with tempfile.TemporaryDirectory(prefix="factor-r6-chain-") as directory:
        output, records, _ = build_group(directory)
        record = records[5]
        target = output.with_name(record["artifact"])
        intent_path = target.with_suffix(".intent.json")
        intent = json.loads(intent_path.read_bytes())
        intent["base_before"]["counts"]["active"] = 1
        intent_path.write_bytes(c.canonical(intent)+b"\n")
        prepared = json.loads(target.read_bytes())
        prepared["intent_sha256"] = c.digest(intent)
        proof_path = target.with_suffix(".creation.json")
        proof = json.loads(proof_path.read_bytes())
        proof["intent_sha256"] = c.digest(intent)
        proof_path.write_bytes(c.canonical(proof)+b"\n")
        prepared["creation_proof_sha256"] = c.digest(proof)
        target.write_bytes(c.canonical(prepared)+b"\n")
        record["sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
        with pytest.raises(runner.LifecycleError, match="R6_INVENTORY_CHAIN"):
            runner.verified_group(output, admission(), "S1", records)


def test_replaced_database_oid_is_rejected_for_recovery_and_cleanup():
    intent, prepared, marker = owned_fixture()
    proof = prepared["creation_proof"]
    replacement = {**marker, "oid": 99}
    audit = {"databases": sorted([*intent["base_before"]["databases"], intent["database"]]),
             "counts": intent["base_before"]["counts"]}
    with pytest.raises(runner.LifecycleError, match="R6_CREATION_PROOF_MISMATCH"):
        runner.validate_recovery_intent(intent, {"claim": {"database": intent["database"]}},
            admission(), "S1", "r5", "interrupt", audit, replacement, proof)
    backend = FakeCleanupBackend(intent, replacement)
    with pytest.raises(runner.LifecycleError, match="R6_CREATION_PROOF_MISMATCH"):
        runner.cleanup_owned_database(intent, prepared, admission(), backend)
    assert backend.drops == []


@pytest.mark.parametrize("field", ["intent_sha256", "marker_sha256", "admission_sha256", "oid"])
def test_creation_proof_tampering_blocks_cleanup(field):
    intent, prepared, marker = owned_fixture()
    prepared["creation_proof"][field] = 99 if field == "oid" else "bad"
    backend = FakeCleanupBackend(intent, marker)
    with pytest.raises(runner.LifecycleError, match="R6_CREATION_PROOF_MISMATCH"):
        runner.cleanup_owned_database(intent, prepared, admission(), backend)
    assert backend.drops == []


def test_pre_drop_write_failure_prevents_drop():
    intent, prepared, marker = owned_fixture()
    backend = FakeCleanupBackend(intent, marker)

    def fail(_proof):
        raise OSError("disk failure")

    backend.pre_drop = fail
    with pytest.raises(OSError):
        runner.cleanup_owned_database(intent, prepared, admission(), backend)
    assert backend.drops == []


def test_pre_drop_proof_survives_ambiguous_drop():
    intent, prepared, marker = owned_fixture()
    backend = FakeCleanupBackend(intent, marker)
    with tempfile.TemporaryDirectory(prefix="factor-r6-proof-") as directory:
        path = Path(directory) / "pre_drop.json"
        backend.pre_drop = lambda proof: runner.write_new(path, proof)
        backend.drop = lambda *_args: (_ for _ in ()).throw(ConnectionError())
        with pytest.raises(runner.LifecycleError, match="R6_DROP_OUTCOME_UNKNOWN"):
            runner.cleanup_owned_database(intent, prepared, admission(), backend)
        proof = json.loads(path.read_bytes())
        assert proof["database_oid"] == 17 and proof["intent_sha256"] == c.digest(intent)
        assert proof["marker_sha256"] == c.digest(marker)
        assert proof["db_bytes_before_drop"] == 42


def test_group_rejects_replaced_oid_before_first_drop():
    with tempfile.TemporaryDirectory(prefix="factor-r6-replacement-") as directory:
        output, records, inventory = build_group(directory)
        group = runner.verified_group(output, admission(), "S1", records)
        intent = group[-1][1]
        _, _, marker = owned_fixture()

        class Backend(FakeCleanupBackend):
            def marker(self, name):
                owner = next(value for _, value, _ in group if value["database"] == name)
                return {**runner.marker_value(owner), "current_database": name,
                        "current_role": runner.OWNER_ROLE, "oid": 99 if owner == intent else 17}

            def sessions(self, name):
                return 0

            def prepared_transactions(self, name):
                return 0

            def database_identity(self, name):
                return 17, runner.OWNER_ROLE

            def database_size(self, name):
                return 42

        backend = Backend(intent, marker)
        backend.inventory = inventory
        with pytest.raises(runner.LifecycleError, match="R6_CREATION_PROOF_MISMATCH"):
            runner.cleanup_group(group, admission(), backend)
        assert backend.drops == []
        assert not list(Path(directory).glob("*.pre_drop.json"))
        assert not list(Path(directory).glob("*.cleanup.json"))


def test_backend_path_is_checked_and_inserted_once(monkeypatch, tmp_path):
    backend = tmp_path / "backend"
    app = backend / "app"
    app.mkdir(parents=True)
    (app / "__init__.py").write_text("", encoding="utf-8")
    monkeypatch.setattr(sys, "path", ["other", str(backend), str(backend)])
    runner.install_backend_path(backend)
    assert sys.path == [str(backend), "other"]
    assert runner.child_environment()["PYTHONPATH"] == "/workspace/backend"


def test_missing_backend_and_missing_package_are_rejected(tmp_path):
    backend = tmp_path / "backend"
    with pytest.raises(runner.LifecycleError, match="R6_BACKEND_PATH"):
        runner.install_backend_path(backend)
    (backend / "app").mkdir(parents=True)
    with pytest.raises(runner.LifecycleError, match="R6_BACKEND_PATH"):
        runner.install_backend_path(backend)


def test_symlink_backend_is_rejected(monkeypatch, tmp_path):
    backend = tmp_path / "backend"
    (backend / "app").mkdir(parents=True)
    (backend / "app" / "__init__.py").touch()
    original = Path.is_symlink
    monkeypatch.setattr(Path, "is_symlink", lambda path: path == backend or original(path))
    with pytest.raises(runner.LifecycleError, match="R6_BACKEND_PATH"):
        runner.install_backend_path(backend)


def test_preflight_only_calls_bootstrap_and_never_workload(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(runner, "bootstrap_app", lambda: calls.append("bootstrap"))
    for name in ("run_case", "create_owned_database", "seed", "execute",
                 "cleanup_successful_group"):
        monkeypatch.setattr(runner, name, lambda *args: pytest.fail("WORKLOAD"))
    output = tmp_path / "preflight.json"
    runner.preflight_only("S1", admission(), output)
    assert calls == ["bootstrap"]
    assert json.loads(output.read_bytes())["status"] == "PREFLIGHT_ONLY_PASS_REVIEW_REQUIRED"
    tree = ast.parse(Path(runner.__file__).read_text(encoding="utf-8"))
    main = next(node for node in tree.body
                if isinstance(node, ast.FunctionDef) and node.name == "main")
    branch = next(node for node in main.body if isinstance(node, ast.If)
                  and ast.unparse(node.test) == "args.preflight_only")
    assert isinstance(branch.body[-1], ast.Return)
    run = next(node for node in ast.walk(main) if isinstance(node, ast.Call)
               and isinstance(node.func, ast.Name) and node.func.id == "run_case")
    assert branch.lineno < run.lineno


def test_safe_child_failure_exclusive_and_parent_propagates_no_secrets(tmp_path):
    correlation = dict(tier="S1", version="r5", scenario="publish", recovery=False)
    secret = "postgresql://user:password@private/traceback"
    value = runner.safe_child_failure("app_import_settings", ModuleNotFoundError(secret),
                                      correlation)
    path = tmp_path / "child.bootstrap.json"
    runner.write_new(path, value)
    assert secret not in path.read_text(encoding="utf-8")
    assert runner.read_child_failure(path, correlation) == {
        "child_stage": "app_import_settings", "child_exception_class": "ModuleNotFoundError"}
    with pytest.raises(FileExistsError):
        runner.write_new(path, value)
    assert runner.read_child_failure(path, {**correlation, "recovery": True}) == {
        "child_stage": "DIAGNOSTIC_UNAVAILABLE", "child_exception_class": "UNKNOWN"}
    path.write_text(json.dumps({**value, "traceback": secret}), encoding="utf-8")
    assert runner.read_child_failure(path, correlation)["child_stage"] == "DIAGNOSTIC_UNAVAILABLE"


def test_safe_child_failure_limits_unknown_exception_class():
    class SecretException(Exception):
        pass

    value = runner.safe_child_failure("pg_identity", SecretException("secret"), {})
    assert value["exception_class"] == "OtherException"
    assert "secret" not in json.dumps(value).lower()


def test_physical_guard_is_read_only_and_precedes_app_import():
    guard = ast.parse((ROOT / "scripts/v14_test_database.py").read_text(encoding="utf-8"))
    function = next(node for node in guard.body
                    if isinstance(node, ast.FunctionDef) and node.name == "verified_test_url")
    sql = [node.value for node in ast.walk(function) if isinstance(node, ast.Constant)
           and isinstance(node.value, str) and node.value.startswith(("SHOW ", "SELECT "))]
    assert set(sql) == {"SHOW server_version_num",
                        "SELECT current_setting('v14.test_instance',true)",
                        "SELECT system_identifier FROM pg_control_system()"}
    tree = ast.parse(Path(runner.__file__).read_text(encoding="utf-8"))
    bootstrap = next(node for node in tree.body
                     if isinstance(node, ast.FunctionDef) and node.name == "bootstrap_app")
    calls = [node for node in ast.walk(bootstrap) if isinstance(node, ast.Call)
             and isinstance(node.func, ast.Name)]
    verified = next(node for node in calls if node.func.id == "verified_test_url")
    installed = next(node for node in calls if node.func.id == "install_backend_path")
    imports = [node for node in ast.walk(bootstrap) if isinstance(node, ast.ImportFrom)
               and node.module and node.module.startswith("app.")]
    assert imports and verified.lineno < installed.lineno < min(node.lineno for node in imports)


def test_recovery_probe_runs_exactly_one_job_and_checks_full_output():
    expected = {"stock_factor_daily": [{"symbol": "synthetic", "value": 1}]}
    evidence = {"jobs": []}
    calls = {"factor": 0, "store": 0, "before_publication": 0}
    observed = []

    def job_run():
        observed.append("job")
        calls.update(factor=1, store=1, before_publication=1)
        evidence["jobs"].append({"token_matches": True, "active_jobs": 0})
        return ("SUCCESS", "PUBLISHED"), ("synthetic",)

    runner.recovery_probe(job_run, lambda: copy.deepcopy(expected), expected, evidence, calls)
    assert observed == ["job"]
    assert evidence["recovery_probe"] == dict(job_count=1, interrupted_status="FAILED",
        interrupted_publication="ABORTED", repeat_reconciliation="ALREADY_RECONCILED",
        before_sha256=c.digest(expected), after_sha256=c.digest(expected))


@pytest.mark.parametrize("fault", ["terminal", "lineage", "active", "factor", "store",
                                   "observer", "output", "two_jobs"])
def test_recovery_probe_fails_closed_on_incomplete_evidence(fault):
    expected = {"stock_factor_daily": [1]}
    evidence = {"jobs": []}
    calls = {"factor": 1, "store": 1, "before_publication": 1}
    reads = []

    def read_output():
        reads.append(1)
        return {"stock_factor_daily": [2]} if fault == "output" and len(reads) > 1 else expected

    def job_run():
        job = {"token_matches": fault != "lineage", "active_jobs": int(fault == "active")}
        evidence["jobs"].append(job)
        if fault == "two_jobs":
            evidence["jobs"].append(job)
        if fault in ("factor", "store"):
            calls[fault] = 0
        if fault == "observer":
            calls["before_publication"] = 0
        return (("FAILED", "ABORTED") if fault == "terminal" else ("SUCCESS", "PUBLISHED")), ()

    with pytest.raises(ValueError):
        runner.recovery_probe(job_run, read_output, expected, evidence, calls)
    assert "recovery_probe" not in evidence


def test_recovery_dispatch_preserves_three_job_publish_and_one_deadline():
    tree = ast.parse(Path(runner.__file__).read_text(encoding="utf-8"))
    funcs = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    execute_text = ast.unparse(funcs["execute"])
    assert "if recovery is not None:" in execute_text
    assert "recovery_probe(job_run" in execute_text
    assert execute_text.count("= job_run()") == 4  # gap plus the three normal publish jobs
    recovery_text = ast.unparse(funcs["recover_owned_child"])
    assert "validate_exit(" in recovery_text
    assert "RECONCILED_ABORTED" in recovery_text and "ALREADY_RECONCILED" in recovery_text
    assert "R6_RECOVERY_ACTIVE_JOB" in recovery_text
    assert recovery_text.count("compare_outputs(") == 2
    main_text = ast.unparse(funcs["main"])
    assert "remaining = config(args.tier)['seconds'] - (perf_counter() - run_started)" in main_text
    assert "timeout=remaining" in main_text and "R6_TIMEOUT" in main_text
    assert c.config("S1")["seconds"] == 900
    case_text = ast.unparse(funcs["run_case"])
    assert case_text.index("validate_exit(") < case_text.index("bootstrap_app()")
    assert case_text.index("recover_owned_child(") < case_text.index("execute(")
    assert "execute(factory, tier, scenario, evidence, stack, recovery=recovery)" in case_text


@pytest.mark.parametrize("scenario,proof", [("publish", {}), ("interrupt", {}),
                                             ("interrupt", {"owned_pid": -1})])
def test_invalid_recovery_is_rejected_before_bootstrap(monkeypatch, tmp_path, scenario, proof):
    monkeypatch.setitem(sys.modules, "resource", object())
    monkeypatch.setattr(runner, "bootstrap_app", lambda: pytest.fail("BOOTSTRAP"))
    with pytest.raises((ValueError, KeyError)):
        runner.run_case("S1", scenario, "r5", admission(), tmp_path / "case.json", recovery=proof)


@pytest.mark.parametrize("fault", ["digest", "job_count", "lineage", "abort", "observer"])
def test_completed_interrupt_requires_probe_proof(fault):
    with tempfile.TemporaryDirectory(prefix="factor-r6-probe-") as directory:
        output, records, _ = build_group(directory)
        group = runner.verified_group(output, admission(), "S1", records)
        prepared = copy.deepcopy(next(case for _, _, case in group
                                      if case["scenario"] == "interrupt"))
        if fault == "digest":
            prepared["recovery_probe"]["after_sha256"] = "wrong"
        elif fault == "job_count":
            prepared["recovery_probe"]["job_count"] = 2
        elif fault == "lineage":
            prepared["jobs"][0]["token_matches"] = False
        elif fault == "abort":
            prepared["recovery_probe"]["repeat_reconciliation"] = "unknown"
        else:
            prepared["calls"]["before_publication"] = 0
        with pytest.raises(runner.LifecycleError, match="R6_INCOMPLETE_CASE"):
            runner.validate_completed_case(prepared)


@pytest.mark.parametrize("fault", ["deadline", "before_digest", "same_job"])
def test_group_rejects_unverified_interrupt_before_cleanup(fault):
    with tempfile.TemporaryDirectory(prefix="factor-r6-probe-group-") as directory:
        output, records, _ = build_group(directory)
        record = next(row for row in records if row["scenario"] == "interrupt")
        target = output.with_name(record["artifact"])
        case = json.loads(target.read_bytes())
        if fault == "deadline":
            record["total_run_wall_seconds"] = 901
        elif fault == "before_digest":
            claim_path = target.with_suffix(".interrupt.json")
            exit_path = target.with_suffix(".exit.json")
            claim = json.loads(claim_path.read_bytes())
            claim["before"] = {"stock_factor_daily": ["changed"]}
            proof = json.loads(exit_path.read_bytes())
            proof["claim"] = claim
            claim_path.write_bytes(c.canonical(claim) + b"\n")
            exit_path.write_bytes(c.canonical(proof) + b"\n")
        else:
            claim = json.loads(target.with_suffix(".interrupt.json").read_bytes())
            case["jobs"][0]["job_id"] = claim["job_id"]
            target.write_bytes(c.canonical(case) + b"\n")
            record["sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
        with pytest.raises(runner.LifecycleError, match="R6_RECOVERY_PROOF"):
            runner.verified_group(output, admission(), "S1", records)
        assert not list(Path(directory).glob("*.cleanup.json"))


def phase_fixture(tmp_path):
    target = tmp_path / "synthetic-case.json"
    identity = runner.phase_identity(target, admission(), "S1", "baseline", "publish", "initial")
    diagnostics = runner.PhaseDiagnostics(target, identity)
    return target, identity, diagnostics


def s3_stage_job(diagnostics, outcome="SUCCESS", chunks=2):
    for stage in runner.BUSINESS_STAGES:
        for _ in range(chunks if stage in {"factor", "theme", "opportunity"} else 1):
            with diagnostics.phase(stage):
                with diagnostics.phase("candidate_store", stride=128):
                    diagnostics.counts["batch_count"] += 1
    diagnostics.emit("worker_job", "PROGRESS", dict(
        status=outcome, publication="PUBLISHED" if outcome == "SUCCESS" else "ABORTED"))


@pytest.mark.parametrize("observed", [False, True])
def test_s3_no_stage_gap_requires_terminal_observation(tmp_path, observed):
    target, identity, diagnostics = phase_fixture(tmp_path)
    setup_phase_prefix(diagnostics)
    diagnostics.counts["job_count"] = 1
    with diagnostics.phase("workload"), diagnostics.phase("worker_job"):
        if observed:
            diagnostics.emit("worker_job", "PROGRESS", dict(status="FAILED",
                                                             publication="ABORTED"))
    with diagnostics.phase("result_verification"):
        pass
    report = runner.read_phases(target, identity)
    assert report["classification"] == ("COMPLETE" if observed else "INVALID")
    assert report["jobs"][0]["outcome"] == ("FAILED" if observed else "UNKNOWN")
    if not observed:
        with pytest.raises(runner.LifecycleError, match="R6_PHASE_INCOMPLETE"):
            runner.require_case_phases({"initial": report, "recovery": report}, False)


@pytest.mark.parametrize("close_roots", [False, True])
def test_s3_exception_before_stages_preserves_unknown_job(tmp_path, close_roots):
    target, identity, diagnostics = phase_fixture(tmp_path)
    setup_phase_prefix(diagnostics)
    diagnostics.counts["job_count"] = 1
    if close_roots:
        with diagnostics.phase("workload"):
            with pytest.raises(OSError), diagnostics.phase("worker_job"):
                raise OSError("offline observer unavailable")
        with diagnostics.phase("result_verification"):
            pass
    else:
        with pytest.raises(OSError), diagnostics.phase("workload"), diagnostics.phase("worker_job"):
            raise OSError("offline observer unavailable")
    report = runner.read_phases(target, identity)
    assert report["classification"] == "PARTIAL"
    assert report["jobs"][0]["outcome"] == "UNKNOWN"
    assert report["jobs"][0]["end_elapsed"] is not None
    with pytest.raises(runner.LifecycleError, match="R6_PHASE_INCOMPLETE"):
        runner.require_case_phases({"initial": report, "recovery": report}, False)


@pytest.mark.parametrize("ordinals", [(2,), (3,), (1, 3), (1, 1)])
def test_s3_job_ordinals_must_start_at_one_and_be_sequential(tmp_path, ordinals):
    target, identity, diagnostics = phase_fixture(tmp_path)
    setup_phase_prefix(diagnostics)
    with diagnostics.phase("workload"):
        for ordinal in ordinals:
            diagnostics.counts["job_count"] = ordinal
            with diagnostics.phase("worker_job"):
                diagnostics.emit("worker_job", "PROGRESS", dict(status="FAILED",
                                                                 publication="ABORTED"))
    assert runner.read_phases(target, identity)["classification"] == "INVALID"


def test_s3_first_factor_cannot_skip_trade_status(tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)
    setup_phase_prefix(diagnostics)
    diagnostics.counts["job_count"] = 1
    with diagnostics.phase("workload"), diagnostics.phase("worker_job"):
        with diagnostics.phase("factor"):
            pass
    assert runner.read_phases(target, identity)["classification"] == "INVALID"


@pytest.mark.parametrize("stage", [stage for stage in runner.BUSINESS_STAGES if stage != "factor"])
def test_s3_legacy_ordinal_zero_mixed_schema_is_invalid(tmp_path, stage):
    target, identity, diagnostics = phase_fixture(tmp_path)
    setup_phase_prefix(diagnostics)
    with diagnostics.phase("workload"):
        for _ in range(3):
            with diagnostics.phase("worker_job"):
                diagnostics.counts["job_count"] += 1
                with diagnostics.phase("factor"):
                    pass
                with diagnostics.phase(stage):
                    pass
    with diagnostics.phase("result_verification"):
        pass
    values = [json.loads(p.read_bytes()) for p in sorted(tmp_path.glob("*.phase-*.json"))]
    first = next(value for value in values
                 if value["phase"] == "worker_job" and value["edge"] == "BEGIN")
    assert first["job_count"] == 0
    previous = "0" * 64
    for sequence, value in enumerate(values, 1):
        assert value["sequence"] == sequence and value["previous"] == previous
        assert "observation" not in value
        previous = runner.digest(value)
    assert values[-1]["phase"] == "result_verification" and values[-1]["edge"] == "END"
    report = runner.read_phases(target, identity)
    assert report["classification"] == "INVALID"
    with pytest.raises(ValueError):
        runner.require_case_phases(
            {"initial": report, "recovery": {"classification": "MISSING"}}, False)


def test_s3_legacy_three_jobs_keep_exact_summary_shape_and_admission(tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)
    setup_phase_prefix(diagnostics)
    with diagnostics.phase("workload"):
        for _ in range(3):
            with diagnostics.phase("worker_job"):
                diagnostics.counts["job_count"] += 1
                with diagnostics.phase("factor"):
                    pass
    with diagnostics.phase("result_verification"):
        pass
    paths = sorted(tmp_path.glob("*.phase-*.json"))
    last = json.loads(paths[-1].read_bytes())
    expected = dict(classification="COMPLETE", events=len(paths),
                    last_phase="result_verification", last_edge="END",
                    elapsed=last["elapsed"], sql_count=0, sql_seconds=0.0, sql_inflight=0,
                    batch_count=0, batch_rows=0, job_count=3, chain_sha256=runner.digest(last))
    report = runner.read_phases(target, identity)
    assert report == expected
    runner.require_case_phases({"initial": report, "recovery": {"classification": "MISSING"}},
                              False)


def test_s3_all_stages_order_attribution_and_legacy_admission(monkeypatch, tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)
    monkeypatch.setattr(runner, "ACTIVE_DIAGNOSTICS", diagnostics)
    setup_phase_prefix(diagnostics)

    @runner.diagnosed("worker_job")
    def observed():
        s3_stage_job(diagnostics)

    with diagnostics.phase("workload"):
        for _ in range(3):
            observed()
    with diagnostics.phase("result_verification"):
        pass
    report = runner.read_phases(target, identity)
    assert report["classification"] == "COMPLETE" and report["open_phases"] == []
    assert [job["job_count"] for job in report["jobs"]] == [1, 2, 3]
    for job in report["jobs"]:
        assert job["start_elapsed"] <= job["end_elapsed"]
        assert job["outcome"] == "SUCCESS" and job["publication"] == "PUBLISHED"
    values = [json.loads(p.read_bytes()) for p in sorted(tmp_path.glob("*.phase-*.json"))]
    for ordinal in range(1, 4):
        assert [v["phase"] for v in values if v["job_count"] == ordinal
                and v["edge"] == "BEGIN" and v["phase"] in runner.BUSINESS_STAGES] == [
                    "trade_status", "factor", "factor", "market", "sector", "theme", "theme",
                    "trend_states", "opportunity", "opportunity", "cross_table_quality"]
    runner.require_case_phases({"initial": report, "recovery": {"classification": "MISSING"}},
                              False)
    assert runner.read_phases(target, "f" * 64)["classification"] == "INVALID"
    assert runner.read_phases(target, identity, "recovery")["classification"] == "MISSING"


@pytest.mark.parametrize("stage", runner.BUSINESS_STAGES)
def test_s3_timeout_preserves_open_stage_and_unknown_job(monkeypatch, tmp_path, stage):
    target, identity, diagnostics = phase_fixture(tmp_path)
    monkeypatch.setattr(runner, "ACTIVE_DIAGNOSTICS", diagnostics)
    setup_phase_prefix(diagnostics)

    @runner.diagnosed("worker_job")
    def observed():
        for prior in runner.BUSINESS_STAGES[:runner.BUSINESS_STAGES.index(stage)]:
            with diagnostics.phase(prior):
                pass
        with diagnostics.phase(stage):
            raise TimeoutError("offline deadline")

    with pytest.raises(TimeoutError), diagnostics.phase("workload"):
        observed()
    report = runner.read_phases(target, identity)
    assert report["classification"] == "PARTIAL"
    assert report["open_phases"] == ["workload", "worker_job", stage]
    assert (report["last_phase"], report["last_edge"], report["job_count"]) == (stage, "BEGIN", 1)
    assert report["jobs"] == [dict(job_count=1, start_elapsed=report["jobs"][0]["start_elapsed"],
                                   end_elapsed=None, outcome="UNKNOWN")]
    with pytest.raises(runner.LifecycleError, match="R6_PHASE_INCOMPLETE"):
        runner.require_case_phases({"initial": report, "recovery": report}, False)


@pytest.mark.parametrize("fault", ["skip", "nest", "ordinal", "missing_observation",
                                  "dropped", "foreign_attempt"])
def test_s3_missing_or_misattributed_stages_fail_closed(tmp_path, fault):
    target, identity, diagnostics = phase_fixture(tmp_path)
    setup_phase_prefix(diagnostics)
    diagnostics.counts["job_count"] = 1
    with diagnostics.phase("workload"), diagnostics.phase("worker_job"):
        with diagnostics.phase("trade_status"):
            if fault == "nest":
                with diagnostics.phase("market"):
                    pass
        if fault == "ordinal":
            diagnostics.counts["job_count"] = 2
        if fault == "skip":
            with diagnostics.phase("market"):
                pass
        else:
            for stage in runner.BUSINESS_STAGES[1:]:
                with diagnostics.phase(stage):
                    pass
        if fault != "missing_observation":
            diagnostics.emit("worker_job", "PROGRESS", dict(status="SUCCESS",
                                                            publication="PUBLISHED"))
    with diagnostics.phase("result_verification"):
        pass
    paths = sorted(tmp_path.glob("*.phase-*.json"))
    if fault == "dropped":
        paths[13].unlink()
    if fault == "foreign_attempt":
        value = json.loads(paths[13].read_bytes())
        value["identity"] = runner.phase_identity(target, admission(), "S1", "baseline",
                                                  "publish", "recovery")
        paths[13].write_bytes(c.canonical(value) + b"\n")
    report = runner.read_phases(target, identity)
    assert report["classification"] == "INVALID"
    with pytest.raises(runner.LifecycleError, match="R6_PHASE_INCOMPLETE"):
        runner.require_case_phases({"initial": report, "recovery": report}, False)


def test_s3_stage_wrappers_restore_and_observer_failure_is_durable(monkeypatch, tmp_path):
    from contextlib import ExitStack
    from types import SimpleNamespace

    target, identity, diagnostics = phase_fixture(tmp_path)
    monkeypatch.setattr(runner, "ACTIVE_DIAGNOSTICS", diagnostics)
    calls = []

    def recalc(self, *args, **kwargs):
        calls.append((args, kwargs))
        return 7

    attrs = ("TradeStatusService", "MarketService", "SectorService", "ThemeFactorService",
             "TrendService", "OpportunityService")
    fake = SimpleNamespace(**{a: type(a, (), {"recalc": recalc}) for a in attrs},
                           validate_cross_table_range=lambda *a, **kw: 11)
    setup_phase_prefix(diagnostics)
    diagnostics.counts["job_count"] = 1
    with pytest.raises(OSError), diagnostics.phase("workload"), diagnostics.phase("worker_job"):
        with ExitStack() as stack:
            runner.instrument_recalculation_stages(stack, fake)
            for attr in attrs:
                assert getattr(fake, attr)().recalc("start", calc_run_id="synthetic") == 7
                if attr == "TradeStatusService":
                    with diagnostics.phase("factor"):
                        pass
            assert fake.validate_cross_table_range(None, job_id="synthetic") == 11
        assert all(getattr(fake, attr).recalc is recalc for attr in attrs)
        with diagnostics.phase("publication"):
            with diagnostics.phase("publication_observer"):
                raise OSError("offline observer failure")
    report = runner.read_phases(target, identity)
    assert report["classification"] == "PARTIAL"  # No independently observed job outcome.
    assert report["jobs"][0]["outcome"] == "UNKNOWN"
    values = [json.loads(p.read_bytes()) for p in tmp_path.glob("*.phase-*.json")]
    assert any(v["phase"] == "publication_observer" and v["edge"] == "FAIL" for v in values)
    assert len(calls) == 6


def test_s3_stage_and_store_event_volume_is_bounded(monkeypatch, tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)
    monkeypatch.setattr(runner, "ACTIVE_DIAGNOSTICS", diagnostics)
    setup_phase_prefix(diagnostics)

    @runner.diagnosed("worker_job")
    def observed():
        s3_stage_job(diagnostics, chunks=36)
        for _ in range(3000):
            with diagnostics.phase("candidate_store", stride=128):
                diagnostics.counts["batch_count"] += 1

    with diagnostics.phase("workload"):
        for _ in range(3):
            observed()
    with diagnostics.phase("result_verification"):
        pass
    report = runner.read_phases(target, identity)
    assert report["classification"] == "COMPLETE"
    paths = list(tmp_path.glob("*.phase-*.json"))
    assert len(paths) < runner.EVENT_LIMIT == 1024
    assert all(p.stat().st_size <= runner.EVENT_BYTES == 1024 for p in paths)
    assert sum(p.stat().st_size for p in paths) < 1024 * 1024


@pytest.mark.parametrize("fault", [None, "missing", "counter", "outcome"])
def test_s3_schema_compatibility_at_parent_cleanup_admission(monkeypatch, tmp_path, fault):
    output, records, _ = build_group(str(tmp_path))
    # Unmodified historical summaries still have exactly their original shape.
    assert "jobs" not in records[0]["phases"]["initial"]
    assert "open_phases" not in records[0]["phases"]["recovery"]
    assert len(runner.verified_group(output, admission(), "S1", records)) == 14
    record = next(row for row in records if row["scenario"] == "publish")
    target = output.with_name(record["artifact"])
    for path in tmp_path.glob(f"{target.stem}.phase-initial-*.json"):
        path.unlink()  # Replace only synthetic test fixtures, never retained evidence.
    identity = runner.phase_identity(target, admission(), "S1", record["version"],
                                     "publish", "initial")
    diagnostics = runner.PhaseDiagnostics(target, identity)
    monkeypatch.setattr(runner, "ACTIVE_DIAGNOSTICS", diagnostics)
    setup_phase_prefix(diagnostics)

    @runner.diagnosed("worker_job")
    def observed():
        s3_stage_job(diagnostics)

    with diagnostics.phase("workload"):
        for _ in range(3):
            observed()
    with diagnostics.phase("result_verification"):
        pass
    record["phases"] = runner.case_phase_report(target, admission(), "S1", record["version"],
                                               "publish")
    assert len(runner.verified_group(output, admission(), "S1", records)) == 14
    paths = sorted(tmp_path.glob(f"{target.stem}.phase-initial-*.json"))
    if fault == "missing":
        paths[13].unlink()
    elif fault in {"counter", "outcome"}:
        path = next(p for p in paths if b'"observation"' in p.read_bytes())
        value = json.loads(path.read_bytes())
        if fault == "counter":
            value.pop("sql_count")
        else:
            value["observation"] = {"status": "RUNNING", "publication": "PREPARING"}
        path.write_bytes(c.canonical(value) + b"\n")
    else:
        return
    import sqlalchemy

    monkeypatch.setattr(sqlalchemy, "create_engine", lambda *_a, **_kw: pytest.fail("connection"))
    with pytest.raises(runner.LifecycleError, match="R6_PHASE_INCOMPLETE"):
        runner.cleanup_successful_group(output, admission(), "S1", records, diagnostics=object())
    assert not list(tmp_path.glob("*.cleanup.json"))


def setup_phase_prefix(diagnostics):
    for phase in ("bootstrap", "owned_database", "migration", "fixture", "seed"):
        with diagnostics.phase(phase):
            pass


def test_timeout_keeps_last_validated_phase_and_inflight_counters(tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)
    setup_phase_prefix(diagnostics)
    # Model abrupt process exit: no context-manager unwinding or final result exists.
    for phase in ("workload", "worker_job", "factor"):
        diagnostics.emit(phase, "BEGIN")
        diagnostics.stack.append(phase)
    diagnostics.counts["job_count"] = 1
    diagnostics.sql_start()
    result = runner.read_phases(target, identity)
    assert result["classification"] == "PARTIAL"
    assert (result["last_phase"], result["last_edge"]) == ("factor", "PROGRESS")
    assert result["sql_count"] == result["sql_inflight"] == 1
    assert result["sql_seconds"] == 0 and result["job_count"] == 1
    with pytest.raises(runner.LifecycleError, match="R6_PHASE_INCOMPLETE"):
        runner.require_case_phases({"initial": result, "recovery": result}, False)
    assert list(tmp_path.glob("*.phase-*.json")) and not target.exists()


def test_missing_and_zero_progress_are_distinct_and_not_success(tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)
    assert runner.read_phases(target, identity)["classification"] == "MISSING"
    with diagnostics.phase("bootstrap"):
        pass
    result = runner.read_phases(target, identity)
    assert result["classification"] == "ZERO_PROGRESS" and result["sql_count"] == 0
    assert result["last_phase"] == "bootstrap" and result["last_edge"] == "END"


@pytest.mark.parametrize("fault", ["truncated", "foreign", "secret", "sql", "sequence",
                                   "previous", "nan", "counter", "boolean", "order", "oversize"])
def test_phase_reader_rejects_malformed_foreign_and_sensitive_data(tmp_path, fault):
    target, identity, diagnostics = phase_fixture(tmp_path)
    with diagnostics.phase("bootstrap"):
        pass
    path = sorted(tmp_path.glob("*.phase-*.json"))[-1]
    value = json.loads(path.read_bytes())
    if fault == "truncated":
        raw = b'{"identity":'
    elif fault == "oversize":
        raw = b"x" * (runner.EVENT_BYTES+1)
    else:
        changes = {"foreign": {"identity": "f" * 64}, "secret": {"password": "private-secret"},
                   "sql": {"sql": "sensitive statement"}, "sequence": {"sequence": 3},
                   "previous": {"previous": "wrong"}, "nan": {"elapsed": float("nan")},
                   "counter": {"batch_rows": 1}, "boolean": {"job_count": True},
                   "order": {"phase": "fixture"}}
        raw = (json.dumps({**value, **changes[fault]}, sort_keys=True,
                          separators=(",", ":"), ensure_ascii=True).encode() + b"\n")
    path.write_bytes(raw)
    result = runner.read_phases(target, identity)
    assert result["classification"] == "INVALID" and result["events"] == 1
    assert result["last_phase"] == "bootstrap" and result["last_edge"] == "BEGIN"
    assert "private-secret" not in json.dumps(result) and "sensitive statement" not in str(result)
    assert path.read_bytes() == raw  # Failed evidence is preserved verbatim.


def test_phase_writer_refuses_unbounded_or_sensitive_fields_and_latches_failure(tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)
    diagnostics.counts["sql"] = "secret text"
    with pytest.raises(ValueError, match="R6_PHASE_COUNTER"):
        diagnostics.emit("bootstrap", "BEGIN")
    assert diagnostics.broken and not list(tmp_path.glob("*.phase-*.json"))
    diagnostics.counts.pop("sql")
    with pytest.raises(ValueError, match="R6_PHASE_LIMIT_OR_FAILURE"):
        diagnostics.emit("bootstrap", "BEGIN")
    assert runner.read_phases(target, identity)["classification"] == "MISSING"


def test_phase_write_or_sync_failure_prevents_wrapped_work(monkeypatch, tmp_path):
    _, _, diagnostics = phase_fixture(tmp_path)
    called = []
    monkeypatch.setattr(runner, "ACTIVE_DIAGNOSTICS", diagnostics)

    def fail(*args):
        raise OSError("sensitive exception")

    monkeypatch.setattr(runner, "write_new", fail)

    @runner.diagnosed("bootstrap")
    def work():
        called.append(True)

    with pytest.raises(OSError):
        work()
    assert not called and diagnostics.broken


def test_sampled_batch_telemetry_is_bounded_and_counts_every_batch(monkeypatch, tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)
    monkeypatch.setattr(runner, "ACTIVE_DIAGNOSTICS", diagnostics)
    setup_phase_prefix(diagnostics)

    @runner.diagnosed("candidate_store", stride=128)
    def batch():
        diagnostics.counts["batch_count"] += 1
        diagnostics.counts["batch_rows"] += 500

    with diagnostics.phase("workload"), diagnostics.phase("worker_job"):
        diagnostics.counts["job_count"] = 1
        for _ in range(1000):
            batch()
    with diagnostics.phase("result_verification"):
        pass
    result = runner.read_phases(target, identity)
    assert result["classification"] == "COMPLETE"
    assert result["batch_count"] == 1000 and result["batch_rows"] == 500000
    files = list(tmp_path.glob("*.phase-*.json"))
    assert len(files) == 32 and all(path.stat().st_size <= runner.EVENT_BYTES for path in files)


def test_phase_limit_stops_writes_and_preserves_existing_evidence(monkeypatch, tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)
    monkeypatch.setattr(runner, "EVENT_LIMIT", 2)
    with diagnostics.phase("bootstrap"):
        pass
    raw = {path.name: path.read_bytes() for path in tmp_path.glob("*.phase-*.json")}
    with pytest.raises(ValueError, match="R6_PHASE_LIMIT_OR_FAILURE"):
        with diagnostics.phase("owned_database"):
            pytest.fail("must stop before work")
    assert {path.name: path.read_bytes() for path in tmp_path.glob("*.phase-*.json")} == raw
    assert runner.read_phases(target, identity)["classification"] != "COMPLETE"


def test_phase_sequence_cannot_skip_workload_or_restart_attempt(tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)
    with diagnostics.phase("bootstrap"):
        pass
    with diagnostics.phase("result_verification"):
        pass
    assert runner.read_phases(target, identity)["classification"] == "INVALID"
    other = runner.PhaseDiagnostics(target, identity)
    with pytest.raises(FileExistsError):
        other.emit("bootstrap", "BEGIN")


def test_durable_phase_scopes_and_original_s2_deadline_are_mandatory():
    tree = ast.parse(Path(runner.__file__).read_text(encoding="utf-8"))
    funcs = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    case = ast.unparse(funcs["run_case"])
    for phase in ("bootstrap", "owned_database", "migration", "fixture", "seed", "recovery",
                  "workload", "result_verification"):
        assert f"phase('{phase}')" in case
    execute = ast.unparse(funcs["execute"])
    for phase in ("worker_job", "factor", "candidate_store", "publication"):
        assert f"diagnosed('{phase}'" in execute
    main = ast.unparse(funcs["main"])
    assert "phases=case_phase_report(" in main and "require_case_phases(" in main
    assert "phase('cleanup')" in main and "timeout=remaining" in main
    assert c.config("S2")["seconds"] == 1800 and c.config("S2")["stocks"] == 150
    assert c.config("S2")["memory"] == 3 * 1024**3 and c.config("S2")["cpu"] == 2


def test_sql_phase_callbacks_serialize_counters_only_and_finish_once(monkeypatch, tmp_path):
    from sqlalchemy import event

    target, identity, diagnostics = phase_fixture(tmp_path)
    callbacks = {}
    monkeypatch.setattr(event, "listen", lambda engine, name, callback: callbacks.update(
        {name: callback}))
    runner.track_phase_sql(object(), diagnostics)
    context = type("Context", (), {})()
    with diagnostics.phase("bootstrap"):
        callbacks["before_cursor_execute"](None, None, "sensitive SQL", {"password": "secret"},
                                            context, False)
        callbacks["after_cursor_execute"](None, None, None, None, context, False)
        error = type("Error", (), {"execution_context": context})()
        callbacks["handle_error"](error)  # The same context cannot double-count completion.
    result = runner.read_phases(target, identity)
    assert result["sql_count"] == 1 and result["sql_inflight"] == 0
    assert result["sql_seconds"] >= 0
    raw = b"".join(path.read_bytes() for path in tmp_path.glob("*.phase-*.json"))
    assert b"sensitive SQL" not in raw and b"password" not in raw and b"secret" not in raw


def test_phase_fsync_failure_latches_and_preserves_partial_file(monkeypatch, tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)

    def fail(_fd):
        raise OSError("sensitive I/O error")

    monkeypatch.setattr(runner.os, "fsync", fail)
    with pytest.raises(OSError):
        diagnostics.emit("bootstrap", "BEGIN")
    assert diagnostics.broken and list(tmp_path.glob("*.phase-*.json"))
    assert runner.read_phases(target, identity)["classification"] != "COMPLETE"


def test_phase_symlink_is_rejected_without_reading_target(monkeypatch, tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)
    diagnostics.emit("bootstrap", "BEGIN")
    original = Path.is_symlink
    monkeypatch.setattr(Path, "is_symlink", lambda path: ".phase-" in path.name or original(path))
    assert runner.read_phases(target, identity)["classification"] == "INVALID"


def test_failure_evidence_never_exports_untrusted_failure_text():
    with tempfile.TemporaryDirectory(prefix="factor-r6-safe-error-") as directory:
        target = Path(directory) / "case.json"
        runner.write_new(target.with_suffix(".intent.json"), {"database": "fixture"})
        runner.write_new(target, {"database_cleanup": "DROPPED_VERIFIED",
                                  "failure_code": "secret-bearing exception text"})
        result = runner.failed_case_details(target, "R6_CHILD_FAILED")
        assert result == {"database_cleanup": "CLEANUP_BLOCKED", "error_code": "R6_CHILD_FAILED",
                          "intent": "case.intent.json"}


@pytest.mark.parametrize("failed_root", ["bootstrap", "owned_database", "migration", "fixture",
                                         "seed", "workload", "result_verification"])
def test_r1_root_fail_is_terminal_even_when_later_roots_succeed(tmp_path, failed_root):
    target, identity, diagnostics = phase_fixture(tmp_path)
    roots = ("bootstrap", "owned_database", "migration", "fixture", "seed", "workload",
             "result_verification")
    for root in roots:
        diagnostics.emit(root, "BEGIN")
        diagnostics.emit(root, "FAIL" if root == failed_root else "END")
    report = runner.read_phases(target, identity)
    assert report["classification"] != "COMPLETE"
    assert (report["last_phase"], report["last_edge"]) == (failed_root, "FAIL")
    with pytest.raises(runner.LifecycleError):
        runner.require_case_phases({"initial": report, "recovery": {"classification": "MISSING"}},
                                   False)


def test_r1_failed_root_cannot_admit_recovery_initial_prefix(tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)
    for root in ("bootstrap", "owned_database", "migration", "fixture", "seed"):
        diagnostics.emit(root, "BEGIN")
        diagnostics.emit(root, "FAIL" if root == "bootstrap" else "END")
    diagnostics.emit("workload", "BEGIN")
    diagnostics.counts["job_count"] = 1
    diagnostics.emit("worker_job", "BEGIN")
    diagnostics.emit("publication", "BEGIN")
    initial = runner.read_phases(target, identity)
    assert initial["classification"] == "INVALID"
    assert (initial["last_phase"], initial["last_edge"]) == ("bootstrap", "FAIL")
    with pytest.raises(runner.LifecycleError):
        runner.require_case_phases({"initial": initial, "recovery": {"classification": "COMPLETE"}},
                                   True)


@pytest.mark.parametrize("fault", ["latched", "exhausted"])
def test_r1_unsampled_call_refuses_failed_or_exhausted_writer(monkeypatch, tmp_path, fault):
    _, _, diagnostics = phase_fixture(tmp_path)
    monkeypatch.setattr(runner, "ACTIVE_DIAGNOSTICS", diagnostics)
    invoked = []

    @runner.diagnosed("candidate_store", stride=128)
    def work():
        diagnostics.counts["batch_count"] += 1
        invoked.append(True)

    work()  # The next call is unsampled.
    if fault == "latched":
        def fail(*args):
            raise OSError("private diagnostic failure")
        monkeypatch.setattr(runner, "write_new", fail)
        with pytest.raises(OSError):
            diagnostics.emit("bootstrap", "BEGIN")
    else:
        monkeypatch.setattr(runner, "EVENT_LIMIT", diagnostics.sequence)
    counts = dict(diagnostics.counts)
    with pytest.raises(ValueError, match="R6_PHASE_LIMIT_OR_FAILURE"):
        work()
    assert invoked == [True] and diagnostics.counts == counts


def test_r1_sql_callback_fails_before_counter_or_work_after_latch(monkeypatch, tmp_path):
    from sqlalchemy import event

    _, _, diagnostics = phase_fixture(tmp_path)
    callbacks = {}
    monkeypatch.setattr(event, "listen", lambda engine, name, callback: callbacks.update(
        {name: callback}))
    runner.track_phase_sql(object(), diagnostics)
    diagnostics.broken = True
    before = dict(diagnostics.counts)
    context = type("Context", (), {})()
    with pytest.raises(ValueError, match="R6_PHASE_LIMIT_OR_FAILURE"):
        callbacks["before_cursor_execute"](None, None, "private SQL", {"secret": "x"},
                                            context, False)
    assert diagnostics.counts == before


@pytest.mark.parametrize("failed_root", ["bootstrap", "owned_database", "migration", "fixture",
                                         "recovery", "workload", "result_verification"])
def test_r1_recovery_root_failure_is_terminal(tmp_path, failed_root):
    target = tmp_path / "recovery.json"
    identity = runner.phase_identity(target, admission(), "S1", "r5", "interrupt", "recovery")
    diagnostics = runner.PhaseDiagnostics(target, identity, "recovery")
    for root in ("bootstrap", "owned_database", "migration", "fixture", "recovery", "workload",
                 "result_verification"):
        diagnostics.emit(root, "BEGIN")
        diagnostics.emit(root, "FAIL" if root == failed_root else "END")
    report = runner.read_phases(target, identity, "recovery")
    assert report["classification"] != "COMPLETE"
    assert (report["last_phase"], report["last_edge"]) == (failed_root, "FAIL")
    initial = {"classification": "PARTIAL", "last_phase": "publication", "last_edge": "BEGIN"}
    with pytest.raises(runner.LifecycleError):
        runner.require_case_phases({"initial": initial, "recovery": report}, True)


def test_r1_expected_nested_failure_can_complete_after_original_semantics(tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)
    setup_phase_prefix(diagnostics)
    with diagnostics.phase("workload"), diagnostics.phase("worker_job"):
        diagnostics.counts["job_count"] = 1
        with pytest.raises(ValueError, match="expected synthetic failure"):
            with diagnostics.phase("publication"):
                raise ValueError("expected synthetic failure")
    with diagnostics.phase("result_verification"):
        pass
    report = runner.read_phases(target, identity)
    assert report["classification"] == "COMPLETE"
    runner.require_case_phases({"initial": report, "recovery": {"classification": "MISSING"}},
                               False)


def test_r1_sql_write_failure_propagates_and_next_callback_stops(monkeypatch, tmp_path):
    from sqlalchemy import event

    target, identity, diagnostics = phase_fixture(tmp_path)
    callbacks = {}
    monkeypatch.setattr(event, "listen", lambda engine, name, callback: callbacks.update(
        {name: callback}))
    runner.track_phase_sql(object(), diagnostics)
    diagnostics.emit("bootstrap", "BEGIN")
    diagnostics.stack.append("bootstrap")

    def fail(*_args):
        raise OSError("private failure")

    monkeypatch.setattr(runner, "write_new", fail)
    context = type("Context", (), {})()
    with pytest.raises(OSError):
        callbacks["before_cursor_execute"](None, None, "private SQL", {"secret": "x"},
                                            context, False)
    assert diagnostics.broken
    counts = dict(diagnostics.counts)
    with pytest.raises(ValueError, match="R6_PHASE_LIMIT_OR_FAILURE"):
        callbacks["before_cursor_execute"](None, None, "private SQL", {"secret": "x"},
                                            context, False)
    assert diagnostics.counts == counts
    assert runner.read_phases(target, identity)["classification"] != "COMPLETE"
    assert b"private" not in b"".join(path.read_bytes() for path in tmp_path.glob("*.json"))


@pytest.mark.parametrize("fault", ["root_fail", "missing"])
def test_r1_group_rejects_failed_or_missing_evidence_before_cleanup_connection(
        monkeypatch, tmp_path, fault):
    import sqlalchemy

    output, records, _ = build_group(str(tmp_path))
    target = output.with_name(records[0]["artifact"])
    paths = sorted(tmp_path.glob(f"{target.stem}.phase-initial-*.json"))
    if fault == "root_fail":
        previous = "0" * 64
        for path in paths:
            value = json.loads(path.read_bytes())
            value["previous"] = previous
            if value["phase"] == "bootstrap" and value["edge"] == "END":
                value["edge"] = "FAIL"
            path.write_bytes(c.canonical(value) + b"\n")
            previous = c.digest(value)
    else:
        # Move this synthetic test-only event out of the evidence namespace.
        paths[0].rename(paths[0].with_suffix(".missing"))
    monkeypatch.setattr(sqlalchemy, "create_engine", lambda *_a, **_k: pytest.fail("connection"))
    with pytest.raises(runner.LifecycleError, match="R6_PHASE_INCOMPLETE"):
        runner.cleanup_successful_group(output, admission(), "S1", records, diagnostics=object())
    assert not list(tmp_path.glob("*.cleanup.json"))


def test_r1_cleanup_root_failure_never_completes(tmp_path):
    target = tmp_path / "group.json"
    identity = runner.phase_identity(target, admission(), "S1", "group", "group", "cleanup")
    diagnostics = runner.PhaseDiagnostics(target, identity, "cleanup")
    diagnostics.emit("cleanup", "BEGIN")
    diagnostics.emit("cleanup", "FAIL")
    report = runner.read_phases(target, identity, "cleanup")
    assert report["classification"] == "PARTIAL" and report["last_edge"] == "FAIL"



# OOM-01-R1: permanent offline regressions; no DB, Worker, Docker or settings.
def oom_rows(count):
    for index in range(count):
        yield {"key": (index * 7919) % max(1, count), "null": None,
               "nested": {"z": [False, "?\n"], "a": 1.0},
               "payload": str(index) + "x" * 256}


@pytest.mark.parametrize("size", [0, 1, 37, 3000])
def test_oom_snapshot_exact_canonical_multiset(snapshot_store, size, monkeypatch):
    monkeypatch.setattr(runner, "SNAPSHOT_RUN_BYTES", 4096)
    monkeypatch.setattr(runner, "SNAPSHOT_RUN_ROWS", 7)
    source = list(oom_rows(size))
    # Mixed input order, identical duplicates and nulls must survive every merge pass.
    source = source[::-1] + source[:3]
    expected = sorted(source, key=c.canonical)
    ref = snapshot_store.create(iter(source), "published", "stock_factor_daily")
    assert ref["rows"] == len(expected)
    assert ref["sha256"] == c.digest(expected)
    assert b"".join(runner.logical_chunks(ref)) == c.canonical(expected)
    runner.compare_outputs(ref, expected)
    runner.compare_outputs(expected, ref)
    assert not list(snapshot_store.root.glob(".r6-sort-*"))
    assert (snapshot_store.root / ref["artifact"]).exists()


def test_snapshot_singleton_merge_promotes_identical_run(snapshot_store, monkeypatch):
    monkeypatch.setattr(runner, "SNAPSHOT_RUN_ROWS", 2)
    monkeypatch.setattr(runner, "SNAPSHOT_RUN_BYTES", 4096)
    monkeypatch.setattr(runner, "SNAPSHOT_FAN_IN", 2)
    # Nine rows form five runs: 5 -> 3 -> 2 promotes the last run twice.
    source = [{"v": value, "nested": {"null": None, "text": "x\n?"}}
              for value in [9, 2, 7, 1, 8, 3, 2, 6, 4]]
    expected = sorted(source, key=c.canonical)
    raw_rows = [c.canonical(row) for row in expected]
    original_rename, original_open = Path.rename, Path.open
    promotions, writes = [], []

    def observe_rename(path, target):
        assert path.parent == target.parent
        assert path.parent.parent == snapshot_store.root
        assert path.parent.name.startswith(".r6-sort-") and not target.exists()
        before = path.read_bytes()
        result = original_rename(path, target)
        assert not path.exists() and target.read_bytes() == before
        promotions.append((path.name, target.name, before))
        return result

    def observe_open(path, mode="r", *args, **kwargs):
        if mode == "xb":
            writes.append(path.name)
        return original_open(path, mode, *args, **kwargs)

    monkeypatch.setattr(Path, "rename", observe_rename)
    monkeypatch.setattr(Path, "open", observe_open)
    ref = snapshot_store.create(iter(source), "candidate", "all_candidates")
    singleton = c.canonical(source[-1]) + b"\n"
    assert promotions == [("0-4", "1-2", singleton), ("1-2", "2-1", singleton)]
    assert writes == ["0-0", "0-1", "0-2", "0-3", "0-4", "1-0", "1-1", "2-0", "complete"]
    header = c.canonical({key: ref[key] for key in (
        "format", "owner", "identity", "kind", "table")}) + b"\n"
    artifact = (snapshot_store.root / ref["artifact"]).read_bytes()
    assert artifact == header + b"".join(raw + b"\n" for raw in raw_rows)
    assert ref["rows"] == len(source) == 9 and ref["bytes"] == len(artifact)
    assert ref["sha256"] == hashlib.sha256(b"[" + b",".join(raw_rows) + b"]").hexdigest()
    assert list(runner.snapshot_rows(ref)) == raw_rows
    runner.validate_snapshot_tree(ref, snapshot_store.root,
                                  snapshot_store.owner, snapshot_store.identity)
    runner.compare_outputs(ref, expected)
    runner.compare_outputs(expected, ref)
    assert snapshot_store.artifacts == [ref]
    forged = dict(ref, rows=ref["rows"] - 1)
    with pytest.raises(ValueError, match="R6_SNAPSHOT_INTEGRITY"):
        list(runner.snapshot_rows(forged))


def test_oom_candidate_jsonb_normalization_is_original(snapshot_store):
    from datetime import date

    source = [dict(table_name="stock_factor_daily", row_key={"date": date(2025, 1, 1)},
                   row_data={"id": 5, "job_id": "excluded", "value": None,
                             "nested": {"id": 7, "job_id": "fact", "format": "domain"}},
                   base_row={"created_at": "generated", "value": 1.0}, is_deleted=False)] * 3
    legacy = [runner.normalize(dict(row)) for row in source]
    for row in legacy:
        for key in ("row_data", "base_row"):
            if row[key] is not None:
                row[key] = runner.normalize_row(row[key])
    ref = snapshot_store.create((runner.candidate_row(row) for row in source),
                                "candidate", "all_candidates")
    assert ref["sha256"] == c.digest(sorted(legacy, key=c.canonical))
    runner.compare_outputs(ref, sorted(legacy, key=c.canonical))
    assert legacy[0]["row_data"]["nested"]["id"] == 7
    assert ref["rows"] == 3


def test_oom_large_rows_and_oversize_fail_closed(snapshot_store, monkeypatch):
    monkeypatch.setattr(runner, "SNAPSHOT_RUN_BYTES", 256 * 1024)
    row = {"data": "x" * (128 * 1024), "null": None}
    ref = snapshot_store.create(iter([row, row]), "published", "stock_factor_daily")
    runner.compare_outputs(ref, [row, row])
    before = {p.name: p.read_bytes() for p in snapshot_store.root.iterdir()}
    with pytest.raises(ValueError, match="R6_SNAPSHOT_ROW_SIZE"):
        snapshot_store.create(iter([{"data": "x" * (256 * 1024)}]),
                              "published", "stock_factor_daily")
    assert {p.name: p.read_bytes() for p in snapshot_store.root.iterdir()} == before


@pytest.mark.parametrize("fault", ["missing", "truncated", "malformed", "order", "digest",
                                  "count", "identity", "kind", "foreign", "version", "path"])
def test_oom_snapshot_tampering_rejected(snapshot_store, fault):
    ref = snapshot_store.create(iter([{"v": 1}, {"v": 2}]), "published", "stock_factor_daily")
    path = snapshot_store.root / ref["artifact"]
    if fault == "missing":
        path.unlink()
    elif fault in {"truncated", "malformed", "order"}:
        lines = path.read_bytes().splitlines(keepends=True)
        if fault == "truncated":
            raw = b"".join(lines)[:-1]
        elif fault == "malformed":
            raw = lines[0] + b"not-json\n" + lines[2]
        else:
            raw = lines[0] + lines[2] + lines[1]
        path.write_bytes(raw)
        ref["bytes"] = len(raw)
    elif fault == "digest":
        ref["sha256"] = "0" * 64
    elif fault == "count":
        ref["rows"] += 1
    elif fault == "identity":
        ref["identity"] = "b" * 64
    elif fault == "kind":
        ref["kind"] = "candidate"
    elif fault == "foreign":
        ref["owner"] = "foreign.json"
    elif fault == "version":
        ref["format"] = "r6.canonical-rows.v99"
    else:
        ref["artifact"] = "../outside.jsonl"
    with pytest.raises((ValueError, OSError)):
        list(runner.snapshot_rows(ref))


def test_oom_comparison_reads_rows_even_when_hashes_equal(snapshot_store, monkeypatch):
    left = snapshot_store.create(iter([{"v": 1}, {"v": 1}]), "published", "stock_factor_daily")
    right = snapshot_store.create(iter([{"v": 1}, {"v": 2}]), "published", "stock_factor_daily")
    # A digest-only comparator would accept this deliberately forged summary.
    right["sha256"] = left["sha256"]
    with pytest.raises(ValueError, match="R6_OUTPUT_DIVERGENCE"):
        runner.compare_outputs(left, right)
    good = snapshot_store.create(iter([{"v": 1}, {"v": 1}]), "published", "stock_factor_daily")
    runner.compare_outputs(left, good)  # Different artifact names are not a divergence.
    with pytest.raises(ValueError, match="R6_OUTPUT_DIVERGENCE"):
        runner.compare_outputs(left, [{"v": 1}])


@pytest.mark.parametrize("fault", ["source", "merge", "fsync", "link", "disk"])
def test_oom_scratch_failure_cleanup_preserves_evidence(snapshot_store, monkeypatch, fault):
    durable = snapshot_store.create(iter([{"old": None}]), "published", "stock_factor_daily")
    path = snapshot_store.root / durable["artifact"]
    raw = path.read_bytes()
    foreign = snapshot_store.root / "unrelated-evidence"
    foreign.write_bytes(b"preserve")
    original_link = runner.os.link
    original_open = Path.open

    def source():
        yield from oom_rows(30)
        if fault == "source":
            raise OSError("injected source")

    def failing_open(self, *args, **kwargs):
        if self.name == "1-0" and fault == "merge":
            raise OSError("injected merge")
        return original_open(self, *args, **kwargs)

    monkeypatch.setattr(runner, "SNAPSHOT_RUN_ROWS", 2)
    monkeypatch.setattr(Path, "open", failing_open)
    if fault == "fsync":
        monkeypatch.setattr(runner.os, "fsync", lambda *a: (_ for _ in ()).throw(OSError("sync")))
    if fault == "link":
        monkeypatch.setattr(runner.os, "link", lambda *a: (_ for _ in ()).throw(FileExistsError()))
    if fault == "disk":
        monkeypatch.setattr(snapshot_store, "disk_check",
                            lambda: (_ for _ in ()).throw(ValueError("R6_SNAPSHOT_DISK")))
    with pytest.raises((OSError, ValueError)):
        snapshot_store.create(source(), "published", "stock_factor_daily")
    assert not list(snapshot_store.root.glob(".r6-sort-*"))
    assert path.read_bytes() == raw and foreign.read_bytes() == b"preserve"
    assert runner.os.link is original_link or fault == "link"


def test_oom_exclusive_atomic_publication_never_overwrites(snapshot_store, monkeypatch):
    class FixedUUID:
        hex = "0" * 32

    monkeypatch.setattr(runner, "uuid4", lambda: FixedUUID())
    first = snapshot_store.create(iter([{"v": 1}]), "published", "stock_factor_daily")
    path = snapshot_store.root / first["artifact"]
    raw = path.read_bytes()
    with pytest.raises(FileExistsError):
        snapshot_store.create(iter([{"v": 2}]), "published", "stock_factor_daily")
    assert path.read_bytes() == raw and path.stat().st_nlink == 1
    assert not list(snapshot_store.root.glob(".r6-sort-*"))


def test_oom_fetch_is_server_side_bounded_and_closed(snapshot_store, monkeypatch):
    class Statement:
        def execution_options(self, **options):
            assert options == dict(stream_results=True, yield_per=runner.SNAPSHOT_FETCH_ROWS,
                                   max_row_buffer=runner.SNAPSHOT_FETCH_ROWS)
            return self

    class Result:
        closed = False

        def mappings(self):
            return self

        def partitions(self, size):
            assert size == runner.SNAPSHOT_FETCH_ROWS
            yield [{"id": 1, "v": None}]
            yield [{"id": 2, "v": 3}]

        def close(self):
            self.closed = True

    class Session:
        def execute(self, statement):
            assert isinstance(statement, Statement)
            return result
        # Any transaction control would fail: there is no commit/rollback API.

    result = Result()
    ref = runner.capture_rows(Session(), Statement(), runner.normalize_row,
                              "published", "stock_factor_daily")
    assert result.closed
    runner.compare_outputs(ref, [{"v": 3}, {"v": None}])
    result = Result()
    with pytest.raises(RuntimeError, match="transform"):
        runner.capture_rows(Session(), Statement(),
            lambda row: (_ for _ in ()).throw(RuntimeError("transform")),
            "published", "stock_factor_daily")
    assert result.closed


def test_oom_memory_regression_legacy_red_streaming_green(snapshot_store, monkeypatch):
    import gc
    import tracemalloc

    monkeypatch.setattr(runner, "SNAPSHOT_RUN_BYTES", 64 * 1024)
    monkeypatch.setattr(runner, "SNAPSHOT_RUN_ROWS", 100)

    def measure(function):
        gc.collect()
        tracemalloc.start()
        try:
            value = function()
            return value, tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()

    def legacy():
        staged = list(oom_rows(12000))
        return c.digest(sorted(staged, key=c.canonical))

    expected, old_peak = measure(legacy)
    small, small_peak = measure(lambda: snapshot_store.create(
        oom_rows(1000), "published", "stock_factor_daily"))
    large, large_peak = measure(lambda: snapshot_store.create(
        oom_rows(12000), "published", "stock_factor_daily"))
    assert large["sha256"] == expected
    # The old materializing path demonstrably fails the very same memory envelope.
    assert old_peak > 8 * 1024**2
    assert small_peak < 2 * 1024**2 and large_peak < 2 * 1024**2
    assert large_peak < old_peak / 4
    assert small["rows"] == 1000 and large["rows"] == 12000


def test_oom_versioned_parent_and_interrupt_binding(snapshot_store, monkeypatch):
    target = snapshot_store.root / "case.json"
    ad = admission()
    identity = runner.phase_identity(target, ad, "S1", "r5", "interrupt", "initial")
    store = runner.SnapshotStore(target.parent, target.name, identity)
    output = {table: store.create(iter([{"v": None}]), "published", table)
              for table in runner.PUBLIC_SNAPSHOT_TABLES}
    candidate = store.create(iter([{"row_data": None}]), "candidate", "all_candidates")
    value = dict(tier="S1", version="r5", scenario="interrupt",
                 snapshot_format=runner.SNAPSHOT_FORMAT, snapshot_identity=identity,
                 snapshot_owner=target.name, output=output, candidate_snapshots=[dict(
                     rows=candidate["rows"], sha256=candidate["sha256"], snapshot=candidate)],
                 snapshot_artifacts=store.artifacts)
    runner.validate_snapshot_case(value, target, ad, current=True)
    inline = {key: [{"v": None}] for key in output}
    assert runner.output_digest(output) == c.digest(inline)
    claim = dict(database="r6_" + "a" * 32 + "_test", job_id="00000000-0000-0000-0000-000000000001",
                 worker="r6-synthetic", token="00000000-0000-0000-0000-000000000002", pid=1234,
                 before=output)
    proof = dict(claim=claim, exit_code=86, owned_pid=1234)
    runner.write_new(target.with_suffix(".exit.json"), proof)
    reloaded = runner.read_metadata(target.with_suffix(".exit.json"))
    c.validate_exit(reloaded, False)
    runner.validate_snapshot_output(
        reloaded["claim"]["before"], target.parent, target.name, identity)
    runner.compare_outputs(reloaded["claim"]["before"], output)
    inline_proof = {**proof, "claim": {**claim, "before": inline}}
    assert runner.output_digest(reloaded) == c.digest(inline_proof)
    assert runner.output_digest(reloaded["claim"]["before"]) == c.digest(inline)
    with pytest.raises(ValueError, match="R6_SNAPSHOT_BINDING"):
        runner.validate_snapshot_case(value, target.with_name("foreign.json"), ad, current=True)
    broken = copy.deepcopy(value)
    del broken["output"]["stock_factor_daily"]
    with pytest.raises(ValueError, match="R6_SNAPSHOT_OUTPUT"):
        runner.validate_snapshot_case(broken, target, ad, current=True)
    (target.parent / output["stock_factor_daily"]["artifact"]).unlink()
    with pytest.raises(ValueError, match="R6_SNAPSHOT_FILE"):
        runner.validate_snapshot_case(value, target, ad, current=True)
    # Legacy inline review is explicit; a new parent run cannot admit old evidence.
    runner.validate_snapshot_case({"output": inline}, target, ad)
    with pytest.raises(ValueError, match="R6_INLINE_NEW_CASE_FORBIDDEN"):
        runner.validate_snapshot_case({"output": inline}, target, ad, current=True)


def test_oom_metadata_read_is_bounded(snapshot_store, monkeypatch):
    path = snapshot_store.root / "large.json"
    monkeypatch.setattr(runner, "SNAPSHOT_METADATA_BYTES", 32)
    path.write_bytes(b" " * 33)
    with pytest.raises(ValueError, match="R6_METADATA_SIZE"):
        runner.read_metadata(path)
    with pytest.raises(ValueError, match="R6_METADATA_SIZE"):
        runner.write_new(snapshot_store.root / "new.json", {"value": "x" * 40})
    assert not (snapshot_store.root / "new.json").exists()


@pytest.mark.parametrize("fault", [None, "missing", "identity", "candidate", "claim", "empty"])
def test_oom_parent_group_validates_full_v1_before_cleanup(snapshot_store, monkeypatch, fault):
    output, records, _ = build_group(snapshot_store.root)
    for record in records:
        target = output.with_name(record["artifact"])
        value = runner.read_metadata(target)
        identity = runner.phase_identity(target, admission(), "S1", record["version"],
                                          record["scenario"], "initial")
        store = runner.SnapshotStore(target.parent, target.name, identity)
        value.update(snapshot_format=runner.SNAPSHOT_FORMAT, snapshot_owner=target.name,
                     snapshot_identity=identity)
        value["output"] = {table: store.create(
            iter([] if record["scenario"] == "gap" else [{"value": None}]), "published", table)
            for table in runner.PUBLIC_SNAPSHOT_TABLES}
        if value["candidate_snapshots"]:
            ref = store.create(iter([{"row_data": None}]), "candidate", "all_candidates")
            value["candidate_snapshots"] = [dict(rows=ref["rows"], sha256=ref["sha256"],
                                                 snapshot=ref)] * 3
        value["snapshot_artifacts"] = store.artifacts
        if record["scenario"] == "interrupt":
            claim_path = target.with_suffix(".interrupt.json")
            exit_path = target.with_suffix(".exit.json")
            claim = runner.read_metadata(claim_path)
            claim["before"] = value["output"]
            claim_path.write_bytes(c.canonical(claim) + b"\n")
            proof = runner.read_metadata(exit_path)
            proof["claim"] = claim
            exit_path.write_bytes(c.canonical(proof) + b"\n")
            sha = runner.output_digest(value["output"])
            value["recovery_probe"].update(before_sha256=sha, after_sha256=sha)
        if record["version"] == "r5" and record["scenario"] == "interrupt":
            if fault == "missing":
                (target.parent / value["output"]["stock_factor_daily"]["artifact"]).unlink()
            elif fault == "identity":
                value["snapshot_identity"] = "0" * 64
            elif fault == "candidate":
                value["candidate_snapshots"][0]["sha256"] = "0" * 64
            elif fault == "claim":
                claim = runner.read_metadata(target.with_suffix(".interrupt.json"))
                other = store.create(iter([{"value": "different"}]),
                                     "published", "stock_factor_daily")
                claim["before"] = {**claim["before"], "stock_factor_daily": other}
                target.with_suffix(".interrupt.json").write_bytes(c.canonical(claim) + b"\n")
                proof = runner.read_metadata(target.with_suffix(".exit.json"))
                proof["claim"] = claim
                target.with_suffix(".exit.json").write_bytes(c.canonical(proof) + b"\n")
            elif fault == "empty":
                value["output"]["stock_factor_daily"] = store.create(
                    iter([]), "published", "stock_factor_daily")
        # Fixture-only metadata mutation; never used on historical project evidence.
        target.write_bytes(c.canonical(value) + b"\n")
        record["sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
    if fault is None:
        group = runner.verified_group(output, admission(), "S1", records)
        assert len(group) == len(records)
    else:
        with pytest.raises((ValueError, OSError)):
            runner.verified_group(output, admission(), "S1", records)
    assert not list(snapshot_store.root.glob("*.pre_drop.json"))
    assert not list(snapshot_store.root.glob("*.cleanup.json"))


def test_oom_nested_publication_phases_remain_fail_closed(tmp_path):
    target, identity, diagnostics = phase_fixture(tmp_path)
    for name in ("bootstrap", "owned_database", "migration", "fixture", "seed"):
        with diagnostics.phase(name):
            pass
    # Historical chains incremented the counter after the first worker BEGIN.
    diagnostics.counts["job_count"] = 0
    with diagnostics.phase("workload"):
        with diagnostics.phase("worker_job"):
            with diagnostics.phase("publication"):
                with diagnostics.phase("publication_observer"):
                    pass
                with diagnostics.phase("candidate_snapshot"):
                    pass
                with diagnostics.phase("publication_gate"):
                    pass
                with diagnostics.phase("original_finish"):
                    pass
    with diagnostics.phase("result_verification"):
        pass
    assert runner.read_phases(target, identity)["classification"] == "COMPLETE"
    interrupted = target.with_name("interrupted.json")
    phases = runner.PhaseDiagnostics(interrupted, identity)
    for name in ("bootstrap", "owned_database", "migration", "fixture", "seed"):
        with phases.phase(name):
            pass
    phases.counts["job_count"] = 1
    for name in ("workload", "worker_job", "publication", "publication_gate"):
        phases.emit(name, "BEGIN")
    report = runner.read_phases(interrupted, identity)
    assert report["classification"] == "PARTIAL"
    assert report["last_phase"] == "publication_gate" and report["last_edge"] == "BEGIN"
    with pytest.raises(runner.LifecycleError, match="R6_PHASE_INCOMPLETE"):
        runner.require_case_phases(
            {"initial": report, "recovery": {"classification": "MISSING"}}, True)


def test_oom_sidecar_link_rejected_without_reading(snapshot_store, monkeypatch):
    ref = snapshot_store.create(iter([{"v": 1}]), "published", "stock_factor_daily")
    path = snapshot_store.root / ref["artifact"]
    original = Path.is_symlink
    monkeypatch.setattr(Path, "is_symlink", lambda p: p == path or original(p))
    monkeypatch.setattr(Path, "open", lambda *a, **k: pytest.fail("linked payload read"))
    with pytest.raises(ValueError, match="R6_SNAPSHOT_FILE"):
        list(runner.snapshot_rows(ref))


def test_oom_disk_preflight_and_scratch_boundaries(snapshot_store, monkeypatch):
    import shutil

    monkeypatch.setattr(runner, "SNAPSHOT_DISK_FLOOR", 100)
    monkeypatch.setattr(runner.shutil, "disk_usage", lambda p: shutil._ntuple_diskusage(100, 1, 99))
    with pytest.raises(ValueError, match="R6_SNAPSHOT_DISK"):
        snapshot_store.create(oom_rows(1), "published", "stock_factor_daily")
    assert list(snapshot_store.root.iterdir()) == []
    with pytest.raises(ValueError, match="R6_SNAPSHOT_BOUNDARY"):
        runner.SnapshotStore(Path.cwd().resolve(), "bad.json", "a" * 64)


def test_oom_capture_failure_prevents_original_finish_by_structure():
    tree = ast.parse(Path(runner.__file__).read_text(encoding="utf-8"))
    execute = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                   and node.name == "execute")
    finish = next(node for node in execute.body if isinstance(node, ast.FunctionDef)
                  and node.name == "finish")
    source = ast.unparse(finish)
    assert source.index("phase('publication_observer')") < source.index(
        "phase('candidate_snapshot')")
    assert source.index("phase('candidate_snapshot')") < source.index("phase('publication_gate')")
    assert source.index("phase('publication_gate')") < source.index("phase('original_finish')")
    assert source.index("capture_rows(") < source.index("original_finish(")
    fetch = ast.unparse(next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                            and node.name == "streamed_rows"))
    assert "result.close()" in fetch and "finally:" in fetch
    assert ".commit(" not in fetch and ".rollback(" not in fetch


@pytest.mark.parametrize("fault", [None, "observer", "candidate", "failure", "cancel", "interrupt"])
def test_oom_real_finish_wrapper_fault_order_offline(snapshot_store, monkeypatch, fault):
    from types import SimpleNamespace

    tree = ast.parse(Path(runner.__file__).read_text(encoding="utf-8"))
    execute = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                   and node.name == "execute")
    finish = copy.deepcopy(next(node for node in execute.body if isinstance(node, ast.FunctionDef)
                                and node.name == "finish"))
    ref = snapshot_store.create(iter([{"row_data": None}]), "candidate", "all_candidates")
    diagnostics = runner.PhaseDiagnostics(snapshot_store.root / "finish.json", "a" * 64)
    monkeypatch.setattr(runner, "ACTIVE_DIAGNOSTICS", diagnostics)
    events = []
    evidence = {"interrupt_file": str(snapshot_store.root / "interrupt.json"),
                "database": "offline"}
    before = {"stock_factor_daily": []}

    def observer(factory):
        events.append("observer")
        if fault == "observer":
            raise ValueError("observer failure")
        return before

    def capture(*args):
        events.append("candidate")
        if fault == "candidate":
            raise ValueError("candidate failure")
        return ref

    def original(*args):
        events.append("original")
        return "original-result"

    def exited(code):
        assert code == 86
        events.append("exit")
        raise RuntimeError("offline exit only")

    class Statement:
        def where(self, *args):
            return self

    env = {**runner.__dict__, "before": before, "factory": object(), "published": observer,
           "capture_rows": capture, "calls": {"before_publication": 0}, "evidence": evidence,
           "faults": {"armed": fault in {"failure", "cancel", "interrupt"}, "fired": False},
           "scenario": fault or "publish", "original_finish": original,
           "timings": {"publication": 0.0}, "select": lambda *a: Statement(),
           "DataPublicationRow": SimpleNamespace(table_name="table", row_key="key", row_data="row",
               base_row="base", is_deleted=False, publication_id="id"),
           "inject_cancel_in_primary": lambda *a: events.append("cancel"),
           "os": SimpleNamespace(getpid=lambda: 1234, _exit=exited)}
    exec(compile(ast.Module(body=[finish], type_ignores=[]),
                 "<offline-existing-finish>", "exec"), env)
    job = SimpleNamespace(id="job", worker_id="worker", execution_token="token")
    with diagnostics.phase("workload"):
        with diagnostics.phase("worker_job"):
            if fault in {"observer", "candidate", "failure", "interrupt"}:
                with pytest.raises((ValueError, RuntimeError)):
                    env["finish"](object(), job, "SUCCESS")
                assert "original" not in events
            else:
                assert env["finish"](object(), job, "SUCCESS") == "original-result"
                assert events == (["observer", "candidate", "cancel", "original"]
                                  if fault == "cancel" else ["observer", "candidate", "original"])
    assert env["calls"]["before_publication"] == 1
    if fault == "interrupt":
        claim = runner.read_metadata(Path(evidence["interrupt_file"]))
        assert claim["before"] == before and events == ["observer", "candidate", "exit"]
    if fault in {"failure", "cancel", "interrupt"}:
        assert env["faults"]["fired"]


def test_oom_metadata_duplicate_keys_rejected(snapshot_store):
    path = snapshot_store.root / "duplicate.json"
    path.write_bytes(b'{"output":{},"output":[]}')
    with pytest.raises(ValueError, match="R6_METADATA_DUPLICATE_KEY"):
        runner.read_metadata(path)


@pytest.mark.parametrize("case", ["empty", "nonempty", "forged_count", "digest", "missing"])
def test_oom_first_publish_guard_requires_validated_actual_rows(snapshot_store, case):
    # Exercise the actual execute() guard without importing or running a Worker.
    tree = ast.parse(Path(runner.__file__).read_text(encoding="utf-8"))
    execute = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                   and node.name == "execute")
    guard = next(node for node in ast.walk(execute) if isinstance(node, ast.Call)
                 and isinstance(node.func, ast.Name) and node.func.id == "require"
                 and len(node.args) == 2 and isinstance(node.args[1], ast.Constant)
                 and node.args[1].value == "R6_EMPTY_FACTORS")
    ref = snapshot_store.create(iter([{"value": None}] if case == "nonempty" else []),
                                "published", "stock_factor_daily")
    if case == "forged_count":
        ref["rows"] = 1
    elif case == "digest":
        ref["sha256"] = "0" * 64
    elif case == "missing":
        (snapshot_store.root / ref["artifact"]).unlink()
    module = ast.fix_missing_locations(ast.Module(body=[ast.Expr(value=guard)], type_ignores=[]))
    code = compile(module, "<offline-actual-empty-factor-guard>", "exec")
    env = {**runner.__dict__, "before": {"stock_factor_daily": ref}}
    if case == "nonempty":
        exec(code, env)
    else:
        error = {"empty": "R6_EMPTY_FACTORS", "forged_count": "R6_SNAPSHOT_INTEGRITY",
                 "digest": "R6_SNAPSHOT_INTEGRITY", "missing": "R6_SNAPSHOT_FILE"}[case]
        with pytest.raises(ValueError, match=error):
            exec(code, env)
