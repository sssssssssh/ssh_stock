"""Standard-library offline tests of the REAL entry point; no operational lease."""

import builtins
import copy
import json
import sys
import tempfile
import time
import types
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from scripts import business_recalc_measure as driver
from scripts import factor02_measurement as measurement
from scripts import factor02_runtime_contract as contract
from scripts import factor02_supervisor as supervisor

RUN = "00000000-0000-4000-8000-000000000001"
WAVE = "00000000-0000-4000-8000-000000000002"


def config():
    return dict(wave_id=WAVE, run_id=RUN, harness_sha="1"*40, app_id="2"*64,
                pg_id="3"*64, app_image=contract.CANDIDATE_POLICY["APP"],
                pg_image=contract.CANDIDATE_POLICY["PG"], scale="Smoke",
                output_name="arm-1.json", marker=WAVE, system_identifier="123456789",
                identity_host_dir=str(Path.cwd()/"offline-identity"),
                source_host_dir=str(Path.cwd()/"offline-source"),
                evidence_host_dir=str(Path.cwd()/"offline-evidence"), pg_volume="synthetic-only",
                secret_host_dir=str(Path.cwd()/"offline-secrets"), lease_name="lease-1.json",
                physical_disks=["4"*64, "4"*64, "5"*64], vhdx=str(Path.cwd()/"offline.vhdx"),
                hard_deadline_epoch=time.time()+300)


class RuntimeContractTests(unittest.TestCase):
    def setUp(self):
        # Explicit test-only approval at the module boundary; no production switch.
        self.approval = patch.object(contract, "APPROVED_POLICY_SHA256", contract.policy_identity())
        self.approval.start()
        self.addCleanup(self.approval.stop)
        self.config = config()
        self.expected = contract.identity_from_config(self.config)
        self.value = dict(self.expected.values(), state="ADMITTED", observed_epoch=time.time())

    def read(self, value=None, expected=None):
        path = Mock()
        path.is_symlink.return_value = False
        path.is_file.return_value = True
        path.stat.return_value.st_size = 1000
        path.read_text.return_value = json.dumps(self.value if value is None else value)
        with patch.object(measurement, "Path", return_value=path):
            return measurement.verify_lease("OFFLINE_RAM", RUN,
                expected=self.expected if expected is None else expected)

    def entry(self, *, value=None, identity_error=None, checkout_error=None, loader=None):
        """Actual main stops at a tripwire replacing first physical DB boundary."""
        db, create, dispatch = Mock(), Mock(), Mock()
        business_imports = []
        original_import = builtins.__import__

        def guarded_import(name, *args, **kwargs):
            if name.split(".")[0] in {"app", "sqlalchemy", "alembic", "psycopg"}:
                business_imports.append(name)
            return original_import(name, *args, **kwargs)

        db.side_effect = RuntimeError("OFFLINE_DB_BOUNDARY")
        module = types.ModuleType("scripts.v14_test_database")
        module.verified_test_url = db
        module.create_engine = create
        worker = types.ModuleType("app.services.job_worker")
        worker.execute_claimed_job = dispatch
        argv = ["offline", "--factor-02", "--arm", "baseline", "--stocks", "10",
                "--months", "1", "--implementation-sha", measurement.BASE, "--run-id", RUN,
                "--supervisor-lease", "OFFLINE_RAM", "--execution-identity", contract.IDENTITY_PATH,
                "--output", "OFFLINE_NEVER_WRITTEN.json"]
        def loaded(*args):
            if identity_error:
                raise identity_error
            return self.expected if loader is None else loader()
        def wait(*args, expected):
            return self.read(value, expected)
        with (
            patch.object(sys, "argv", argv),
            patch.object(builtins, "__import__", side_effect=guarded_import),
            patch.dict("os.environ", {"V14_TEST_INSTANCE": WAVE,
                "V14_TEST_SYSTEM_IDENTIFIER": "123456789"}, clear=False),
            patch.dict(sys.modules, {"scripts.v14_test_database": module,
                                     "app.services.job_worker": worker}),
            patch.object(contract, "verify_identity_mount"),
            patch.object(contract, "read_identity", side_effect=loaded),
            patch.object(contract, "verify_checkout", side_effect=checkout_error),
            patch.object(contract, "prepare_app_environment"),
            patch.object(measurement, "wait_for_supervisor", side_effect=wait),
            patch.object(measurement.Evidence, "watch_supervisor"),
        ):
            with self.assertRaises((ValueError, RuntimeError, OSError)):
                driver.main()
        create.assert_not_called()
        dispatch.assert_not_called()
        self.assertEqual(business_imports, [])
        return db.call_count

    def test_actual_entry_accepts_identity_only_then_reaches_db_tripwire(self):
        self.assertEqual(self.entry(), 1)

    def test_actual_entry_rejects_each_wrong_identity_before_first_db(self):
        for field in contract.BINDINGS:
            with self.subTest(field=field):
                value = copy.deepcopy(self.value)
                value[field] = value[field]+1 if field == "hard_deadline_epoch" else "9"*64
                self.assertEqual(self.entry(value=value), 0)

    def test_actual_entry_rejects_bad_states_times_and_deadlines(self):
        for field, value in (("state", "REVOKED"), ("observed_epoch", time.time()-11),
                             ("observed_epoch", time.time()+30), ("observed_epoch", float("nan")),
                             ("hard_deadline_epoch", float("inf")), ("hard_deadline_epoch", 0)):
            with self.subTest(field=field, value=value):
                self.assertEqual(self.entry(value=dict(self.value, **{field: value})), 0)

    def test_actual_entry_missing_or_invalid_trust_and_checkout_never_connect(self):
        for code in ("F02_IDENTITY_PATH", "F02_IDENTITY_LINK", "F02_IDENTITY_JSON",
                     "F02_IDENTITY_MOUNT", "F02_IMAGE_POLICY_HOLD", "F02_SUPERVISOR_LEASE"):
            with self.subTest(code=code):
                self.assertEqual(self.entry(identity_error=ValueError(code)), 0)
        self.assertEqual(self.entry(checkout_error=ValueError("F02_HARNESS_MISMATCH")), 0)

    def test_no_trust_argument_has_no_legacy_fallback(self):
        with self.assertRaises(TypeError):
            measurement.verify_lease("OFFLINE_RAM", RUN)
        with self.assertRaises(ValueError):
            measurement.verify_lease("OFFLINE_RAM", RUN, expected=None)

    def test_frozen_identity_cannot_follow_lease_replacement(self):
        self.assertEqual(self.read(), self.value)
        for field in contract.BINDINGS:
            with self.subTest(field=field):
                value = dict(self.value)
                value[field] = value[field]+1 if field == "hard_deadline_epoch" else "wrong"
                with self.assertRaises(ValueError):
                    self.read(value)
        with self.assertRaises(FrozenInstanceError):
            self.expected.fields = ()

    def test_watchdog_identity_loss_requests_cancel_and_exits_within_ten_seconds(self):
        for field in ("harness_sha", "app_id", "pg_id", "app_image", "pg_image", "run_id",
                      "wave_id", "policy_sha256", "hard_deadline_epoch", "state", "observed_epoch"):
            with self.subTest(field=field):
                self.watchdog_case(field)

    def watchdog_case(self, field):
        ticks, exits, cancels = [0], [], []
        expected = contract.TrustedIdentity(tuple(sorted(dict(self.expected.values(),
                                                hard_deadline_epoch=1000).items())))
        good = dict(expected.values(), state="ADMITTED", observed_epoch=0)
        bad = dict(good)
        bad[field] = 1001 if field == "hard_deadline_epoch" else "changed"
        reads = [good, bad, bad]
        def verify(*a, **kw):
            current = reads.pop(0)
            path = Mock()
            path.is_symlink.return_value = False
            path.is_file.return_value = True
            path.stat.return_value.st_size = 1000
            path.read_text.return_value = json.dumps(current)
            with patch.object(measurement, "Path", return_value=path):
                return original("RAM", RUN, expected=expected, now=lambda: ticks[0])
        class Stop(BaseException):
            pass
        class Thread:
            def __init__(self, *, target, **kw):
                self.target = target
            def start(self):
                self.target()
        def exit_own(code):
            exits.append(code)
            raise Stop()
        waits = iter((1, 12))
        stop = SimpleNamespace(wait=lambda _: (ticks.__setitem__(0, next(waits)) or False))
        db = Mock()
        db.__enter__ = Mock(return_value=db)
        db.__exit__ = Mock(return_value=False)
        factory = Mock(return_value=db)
        cancel = types.ModuleType("app.api.v1.jobs")
        cancel.cancel_job = lambda *a, **k: cancels.append(1)
        original = measurement.verify_lease
        evidence = measurement.Evidence()
        evidence.root_id, evidence.watch_stop = RUN, stop
        with patch.object(measurement, "verify_lease", side_effect=verify), \
             patch.object(measurement, "time", side_effect=lambda: ticks[0]), \
             patch.object(measurement.threading, "Thread", Thread), \
             patch.object(measurement.os, "_exit", side_effect=exit_own), \
             patch.dict(sys.modules, {"app.api.v1.jobs": cancel}):
            with self.assertRaises(Stop):
                evidence.watch_supervisor(factory, SimpleNamespace(
                    supervisor_lease="RAM", run_id=RUN, execution_expected=expected))
        self.assertEqual(exits, [86])
        self.assertEqual(cancels, [1])
        self.assertEqual(ticks[0], 12)

    def test_policy_requires_reviewed_source_approval_not_config(self):
        with patch.object(contract, "EXECUTION_POLICY_SHA256", None):
            with self.assertRaisesRegex(ValueError, "F02_IMAGE_POLICY_HOLD"):
                contract.app_create_arguments(self.config)
        with patch.object(contract, "EXECUTION_POLICY_SHA256", "0"*64):
            with self.assertRaises(ValueError):
                contract.identity_from_config(self.config)
        changed = dict(self.config, app_image="sha256:"+"9"*64)
        with self.assertRaises(ValueError):
            contract.app_create_arguments(changed)

    def actual(self):
        app = dict(Id=self.config["app_id"], Image=self.config["app_image"], Platform="linux",
                   Config=dict(User="10001:10001", Cmd=contract.command(self.config),
                               WorkingDir="/workspace", Entrypoint=None,
                               Env=[k+"="+v for k, v in
                                    contract.app_environment(self.config).items()]), Mounts=[
                       dict(Type="bind", Destination=dest, Source=self.config[key], RW=rw)
                       for dest, key, rw in (("/workspace", "source_host_dir", False),
                           ("/run/factor02-identity", "identity_host_dir", False),
                           ("/evidence", "evidence_host_dir", True),
                           ("/run/secrets", "secret_host_dir", False))])
        pg = dict(Id=self.config["pg_id"], Image=self.config["pg_image"], Platform="linux",
                  Config=dict(Entrypoint=["docker-entrypoint.sh"],
                              Cmd=contract.pg_command(self.config),
                    Env=[k+"="+v for k, v in contract.pg_environment().items()]),
                  Mounts=[dict(Name=self.config["pg_volume"], Type="volume",
                               Destination="/var/lib/postgresql/data"),
                          dict(Type="bind", Destination="/run/secrets", RW=False,
                               Source=self.config["secret_host_dir"])])
        for role, value in (("app", app), ("pg", pg)):
            value["Config"]["Labels"] = {"space.factor02.wave": WAVE,
                                         "space.factor02.run": RUN}
            memory = (4 if role == "app" else 3)*measurement.GIB
            value["HostConfig"] = dict(NanoCpus=2_000_000_000, Memory=memory, MemorySwap=memory,
                RestartPolicy={"Name": "no"}, Privileged=False, PidMode="", CgroupnsMode="private",
                CapAdd=[], Devices=[], PortBindings={}, ReadonlyRootfs=True,
                CapDrop=["ALL"], SecurityOpt=["no-new-privileges"],
                NetworkMode="container:"+self.config["pg_id"] if role == "app" else "none")
            if role == "app":
                value["HostConfig"]["Tmpfs"] = {
                    "/tmp":"rw,noexec,nosuid,size=64m,uid=10001,gid=10001,mode=700"}
            value["NetworkSettings"] = {"Ports": {}}
        return app, pg

    def test_real_supervisor_rejects_runtime_policy_violations(self):
        mutations = (
            lambda app, pg: app.update(Image="sha256:"+"9"*64),
            lambda app, pg: app["Config"].update(User="root"),
            lambda app, pg: app["Config"].update(Cmd=["python"]),
            lambda app, pg: app["Config"].update(WorkingDir="/app"),
            lambda app, pg: app["Mounts"][0].update(RW=True),
            lambda app, pg: app["Mounts"].append(dict(Destination="/var/run/docker.sock")),
            lambda app, pg: app["HostConfig"].update(NetworkMode="host"),
            lambda app, pg: app["HostConfig"].update(MemorySwap=8*measurement.GIB),
            lambda app, pg: app["HostConfig"].update(NanoCpus=3_000_000_000),
            lambda app, pg: pg["HostConfig"].update(NetworkMode="bridge"),
        )
        for index in range(len(mutations)+1):
            app, pg = self.actual()
            if index:
                mutations[index-1](app, pg)
            def docker(operation, *args, app=app, pg=pg):
                if operation == "volume":
                    return json.dumps([dict(Labels={"space.factor02.wave": WAVE},
                                            Driver="local", Options=None)])
                return json.dumps([app if args[0] == self.config["app_id"] else pg])
            observer = supervisor.LiveObservation(self.config, ".", ".")
            with self.subTest(case=index), patch.object(supervisor, "docker", side_effect=docker), \
                 patch.object(contract, "read_identity", return_value=self.expected):
                if index:
                    with self.assertRaises((ValueError, KeyError)):
                        observer.inspected()
                else:
                    self.assertEqual(observer.inspected(), (app, pg))

    def test_seal_identity_is_exclusive_after_create_before_start(self):
        with tempfile.TemporaryDirectory() as directory:
            self.config["identity_host_dir"] = directory
            self.expected = contract.identity_from_config(self.config)
            app, pg = self.actual()
            app["State"] = dict(Status="created", Running=False)
            with patch.object(contract.subprocess, "Popen") as launch:
                self.assertEqual(contract.seal_created_identity(self.config, app, pg),
                                 self.expected)
                before = (Path(directory)/"identity.json").read_bytes()
                with self.assertRaises(FileExistsError):
                    contract.seal_created_identity(self.config, app, pg)
                self.assertEqual((Path(directory)/"identity.json").read_bytes(), before)
            launch.assert_not_called()

    def test_supervisor_policy_and_command_share_launcher_contract(self):
        app, pg = self.actual()
        contract.verify_runtime(self.config, app, pg, self.expected)
        with patch.object(contract, "verify_checkout") as checkout:
            args = contract.app_create_arguments(self.config)
        checkout.assert_called_once()
        self.assertEqual(args[-len(contract.command(self.config)):], contract.command(self.config))
        for key, wrong in (("User", "root"), ("Cmd", ["python"]), ("WorkingDir", "/app")):
            bad = copy.deepcopy(app)
            bad["Config"][key] = wrong
            with self.subTest(key=key), self.assertRaises(ValueError):
                contract.verify_runtime(self.config, bad, pg, self.expected)
        for index in (0, 1):
            bad = copy.deepcopy(app)
            bad["Mounts"][index]["RW"] = True
            with self.assertRaises(ValueError):
                contract.verify_runtime(self.config, bad, pg, self.expected)

    def test_app_id_observed_after_create_before_identity_and_start(self):
        app, _ = self.actual()
        app["State"] = dict(Status="created", Running=False)
        raw = contract.finalize_created_identity(self.config, app)
        self.assertEqual(json.loads(raw)["app_id"], app["Id"])
        for key, wrong in (("Id", "0"*64), ("State", dict(Status="running", Running=True))):
            with self.subTest(key=key), self.assertRaises(ValueError):
                contract.finalize_created_identity(self.config, dict(app, **{key: wrong}))

    def test_identity_read_rejects_missing_invalid_and_linked_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"identity.json"
            with self.assertRaises(OSError):
                contract.read_identity(path)
            for raw in (b"{", b'{"run_id":1,"run_id":2}', b"[]"):
                path.write_bytes(raw)
                with self.assertRaises((ValueError, TypeError)):
                    contract.read_identity(path)
            path.write_text(json.dumps(self.expected.values()), encoding="utf-8")
            self.assertEqual(contract.read_identity(path), self.expected)
            with patch.object(Path, "is_absolute", return_value=False), \
                    self.assertRaises(ValueError):
                contract.read_identity(path)

    def test_real_identity_file_failures_stop_actual_entry_before_db(self):
        reader = contract.read_identity
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"identity.json"
            self.assertEqual(self.entry(loader=lambda: reader(path)), 0)
            for content in ("{", "[]", '{"run_id":1,"run_id":2}'):
                path.write_text(content, encoding="utf-8")
                self.assertEqual(self.entry(loader=lambda: reader(path)), 0)
            for field in contract.BINDINGS:
                with self.subTest(field=field):
                    value = dict(self.expected.values())
                    value[field] = "invalid"
                    path.write_text(json.dumps(value), encoding="utf-8")
                    self.assertEqual(self.entry(loader=lambda: reader(path)), 0)
            path.write_text(json.dumps(self.expected.values()), encoding="utf-8")
            with patch.object(contract, "EXECUTION_POLICY_SHA256", None):
                self.assertEqual(self.entry(loader=lambda: reader(path)), 0)

    def test_real_missing_lease_keeps_wait_at_original_ten_seconds(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory)/"missing.json"
            ticks = iter((0, 0, 11))
            with patch.object(measurement, "monotonic", side_effect=lambda: next(ticks)), \
                 patch.object(time, "sleep") as sleep, self.assertRaises(ValueError):
                measurement.wait_for_supervisor(missing, RUN, expected=self.expected)
            sleep.assert_called_once_with(.2)

    def test_suspicious_identity_link_metadata_is_rejected(self):
        info = SimpleNamespace(st_mode=0o100644, st_file_attributes=0x400)
        with patch.object(Path, "lstat", return_value=info), self.assertRaises(ValueError):
            contract.read_identity(Path.cwd()/"offline-identity.json")

    def test_configuration_changes_cannot_rebind_existing_expected_identity(self):
        app, pg = self.actual()
        for field in contract.CONFIG_FIELDS:
            changed = dict(self.config)
            changed[field] = 123 if field == "hard_deadline_epoch" else "unexpected"
            with self.subTest(field=field), self.assertRaises((ValueError, KeyError)):
                contract.verify_runtime(changed, app, pg, self.expected)

    def test_readonly_mount_and_writable_alias(self):
        line = "1 0 1:1 /identity /run/factor02-identity ro - ext4 disk rw\n"
        with patch.object(Path, "read_text", return_value=line):
            contract.verify_identity_mount(contract.IDENTITY_PATH)
        for text in (line.replace(" ro ", " rw "), line+
                     "2 0 1:1 / /writable rw - ext4 disk rw\n", ""):
            with patch.object(Path, "read_text", return_value=text), self.assertRaises(ValueError):
                contract.verify_identity_mount(contract.IDENTITY_PATH)

    def test_checkout_checks_actual_head_clean_tree_and_business_before_database(self):
        cases = (["0"*40], ["1"*40, " M scripts/x.py"], ["1"*40, "", "business diff"])
        for outputs in cases:
            values = [SimpleNamespace(returncode=0, stdout=x.encode()) for x in outputs]
            with patch.object(contract.subprocess, "run", side_effect=values), \
                 self.assertRaises(ValueError):
                contract.verify_checkout(self.expected, Path.cwd())

    def test_supervisor_missing_policy_fails_before_container_query(self):
        observer = supervisor.LiveObservation(self.config, ".", ".")
        with patch.object(contract, "EXECUTION_POLICY_SHA256", None), \
             patch.object(supervisor, "docker") as docker, self.assertRaises(ValueError):
            observer.inspected()
        docker.assert_not_called()

    def test_initial_collect_failure_cannot_issue_admitted_lease(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            cfg = dict(self.config, arm_index=1)
            now = time.monotonic()
            wave = dict(started_monotonic=now, started_epoch=time.time())
            observer = Mock()
            observer.collect.side_effect = ValueError("F02_CONTAINER_METRICS")
            leases = []
            with patch.object(Path, "read_text", return_value=json.dumps(wave)), \
                 patch.object(Path, "exists", return_value=False), \
                 patch.object(supervisor, "write_new"), \
                 patch.object(supervisor, "LiveObservation", return_value=observer), \
                 patch.object(supervisor, "verify_wave_inventory"), \
                 patch.object(supervisor, "persist_result", side_effect=lambda p, f, v: v), \
                 patch.object(supervisor, "renew_lease", side_effect=lambda p, v: leases.append(v)):
                result = supervisor.monitor(cfg, path, path, path/"supervisor-1.json")
            self.assertEqual(result["cleanup"], "RETAINED")
            self.assertEqual(result["wave_closure"], "CONFIRMED")
            self.assertEqual([x["state"] for x in leases], ["REVOKED"])

    def test_migration_failure_never_yields_business_database(self):
        admin_db = Mock()
        admin_db.__enter__ = Mock(return_value=admin_db)
        admin_db.__exit__ = Mock(return_value=False)
        admin_db.execute.return_value.mappings.return_value.one.return_value = {
            "oid": 123, "owner": "factor02_owner"}
        admin = Mock(connect=Mock(return_value=admin_db))
        migration_db = Mock()
        migration_db.__enter__ = Mock(return_value=migration_db)
        migration_db.__exit__ = Mock(return_value=False)
        engine = Mock(begin=Mock(return_value=migration_db))
        sql = types.ModuleType("sqlalchemy")
        sql.create_engine = Mock(side_effect=[admin, engine])
        sql.text = lambda x: x
        orm = types.ModuleType("sqlalchemy.orm")
        orm.sessionmaker = Mock()
        v14 = types.ModuleType("scripts.v14_test_database")
        v14.verified_test_url = Mock(return_value=Mock())
        alembic = types.ModuleType("alembic")
        alembic.command = Mock()
        alembic.command.upgrade.side_effect = ValueError("OFFLINE_MIGRATION_FAILURE")
        cfg = types.ModuleType("alembic.config")
        cfg.Config = Mock(return_value=SimpleNamespace(attributes={}))
        entered = Mock()
        args = SimpleNamespace(supervisor_lease="RAM", run_id=RUN, output=Path("RAM.json"),
                               execution_expected=self.expected)
        with patch.dict(sys.modules, {"sqlalchemy": sql, "sqlalchemy.orm": orm,
                "scripts.v14_test_database": v14, "alembic": alembic, "alembic.config": cfg}), \
             patch.dict("os.environ", {"V14_TEST_INSTANCE": WAVE,
                                       "V14_TEST_SYSTEM_IDENTIFIER": "123456789"}), \
             patch.object(measurement, "verify_lease", return_value=self.value), \
             patch.object(measurement, "write_new"), self.assertRaises(ValueError):
            with measurement.owned_database(None, args, {"harness_sha": "1"*40}):
                entered()
        entered.assert_not_called()
        orm.sessionmaker.assert_not_called()
        admin.dispose.assert_called_once()
        engine.dispose.assert_called_once()


if __name__ == "__main__":
    unittest.main()
