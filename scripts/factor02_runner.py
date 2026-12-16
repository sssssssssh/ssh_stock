"""One explicit, synthetic-only entry point: smoke or committed baseline.

Owner command supplies execution intent. A plan records technical identity, not
approval. This module reuses Launcher, Supervisor, Lease and ResourceGuard; it
does not implement a second database, seed, Worker or Publication engine.
"""

import argparse
import json
import os
import time
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

from scripts import factor02_runtime_contract as runtime
from scripts import factor02_supervisor as supervisor
from scripts import factor02_wave_launcher as launcher
from scripts.factor02_measurement import require


def prepare_parent(path):
    """Only missing ancestors; no links, existing files or unrelated mutations."""
    path = Path(path).absolute()
    missing, current = [], path
    while not current.exists():
        require(not current.is_symlink(), "F02_IDENTITY_LINK")
        missing.append(current)
        current = current.parent
    for ancestor in (current, *current.parents):
        info = ancestor.lstat()
        require(
            ancestor.is_dir()
            and not ancestor.is_symlink()
            and not getattr(info, "st_file_attributes", 0) & 0x400,
            "F02_IDENTITY_LINK",
        )
    for directory in reversed(missing):
        directory.mkdir()  # Exclusive. A race fails; never adopt its replacement.
    return path


@contextmanager
def execution_lock(source):
    """Exclusive project runtime lock. Stale/unknown owners require investigation.

    Never removes an existing lock, never retries, and never holds authorization.
    Release only our own exact file after Launcher has returned its exit proof.
    """
    source = Path(source).absolute()
    parent = prepare_parent(source.parent / (source.name + ".codex_tmp"))
    path = parent / "factor02-active.lock"
    supervisor.ADMISSION_STAGE.set("CLAIM")
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        stream.write(json.dumps(dict(pid=os.getpid(), started_epoch=time.time())))
        stream.flush()
        os.fsync(stream.fileno())
        held = os.fstat(stream.fileno())
        try:
            yield
        finally:
            actual = path.lstat()
            require(
                (actual.st_dev, actual.st_ino) == (held.st_dev, held.st_ino)
                and not path.is_symlink(),
                "F02_EXECUTION_IDENTITY_CHANGED",
            )
    # Windows cannot unlink a held CRT file. Identity is rechecked after close.
    actual = path.lstat()
    require(
        (actual.st_dev, actual.st_ino) == (held.st_dev, held.st_ino),
        "F02_EXECUTION_IDENTITY_CHANGED",
    )
    path.unlink()


def build_plan(mode, source, vhdx, fallback, *, wave_id=None):
    """Read-only full preflight. Does not create Wave paths or Docker resources."""
    require(mode in {"smoke", "baseline"} | runtime.COMPARE_MODES, "F02_SCALE")
    is_compare = mode in runtime.COMPARE_MODES
    root = Path(source).absolute()
    temporary = root.parent / (root.name + ".codex_tmp")
    backup = Path(fallback).absolute()
    supervisor.ADMISSION_STAGE.set("WAVE_VALIDATION")
    snapshot = runtime.checkout_snapshot(
        root,
        allow_factor03_business=is_compare,
        allow_factor08_business=(mode == "factor08-compare"),
    )
    require(mode == "smoke" or not snapshot["dirty"], "F02_DIRTY_CHECKOUT")
    # Baseline verifies static source pins; compare modes restrict business diff allowlist.
    if mode == "baseline" or is_compare:
        from scripts.factor02_cpd_admission import repository_facts

        facts = repository_facts(root)
        if mode == "factor08-compare":
            business_ok = facts.get("factor08_business_sources_verified") is True
        elif is_compare:
            business_ok = facts.get("factor03_business_sources_verified") is True
        else:
            business_ok = facts.get("business_sources_verified") is True
        require(
            facts["pinned_sources_verified"]
            and business_ok
            and facts["head"] == facts["origin_master"] == snapshot["head"],
            "F02_CHECKOUT_IDENTITY",
        )
    supervisor.ADMISSION_STAGE.set("HOST_VHDX")
    host = supervisor.host_preflight(vhdx, temporary, backup)
    wave = wave_id or str(uuid4())
    budget = 7200 if mode == "smoke" else 28800
    serial_apps = 1 if mode == "smoke" else (12 if is_compare else 9)
    plan = dict(
        schema="factor02.execution-plan.v1",
        execution_mode=mode,
        wave_id=wave,
        business_sha=snapshot["head"] if is_compare else runtime.BUSINESS_SHA,
        harness_sha=snapshot["head"],
        checkout=snapshot,
        policy_sha256=runtime.require_policy(),
        budget_seconds=budget,
        resources=dict(
            pg=1,
            volumes=1,
            serial_apps=serial_apps,
            concurrent_containers=2,
            new_networks=0,
            new_images=0,
        ),
        expires_epoch=time.time() + budget,
        source=str(root),
        evidence=str(temporary / wave),
        private=str(temporary / "factor02_private" / wave),
        fallback=str(backup / wave),
        vhdx=str(Path(vhdx).absolute()),
        vhdx_identity={k: host["identity"][k] for k in ("volume", "device", "inode")},
        physical_disks=launcher.physical_disks(vhdx, temporary, backup),
    )
    supervisor.ADMISSION_STAGE.set("WAVE_VALIDATION")
    launcher.validate_plan(plan)
    return plan


def execute(mode, source, vhdx, fallback):
    """No retries or replacement arms. Exit uncertainty deliberately retains lock."""
    root = Path(source).absolute()
    temporary = prepare_parent(root.parent / (root.name + ".codex_tmp"))
    prepare_parent(temporary / "factor02_private")
    prepare_parent(fallback)
    with execution_lock(root):
        plan = build_plan(mode, root, vhdx, fallback)
        result = launcher.Launcher(plan).run()
        # If cleanup/exit is unconfirmed, preserve the runtime lock for inspection.
        require(
            result.get("status") == "COMPLETE"
            or result.get("exit") in {"CONFIRMED", "NOT_CREATED"},
            "F02_EXIT_UNCONFIRMED",
        )
        return dict(
            result,
            execution_mode=mode,
            wave_id=plan["wave_id"],
            valid_performance_samples=0 if mode == "smoke" else len(result.get("arms", [])),
        )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "mode",
        choices=(
            "smoke", "baseline", "factor03-compare", "factor04-compare",
            "factor05-compare", "factor06-compare", "factor08-compare",
        ),
    )
    parser.add_argument("--vhdx", type=Path, required=True, help="actual configured Docker disk")
    parser.add_argument("--fallback", type=Path, required=True, help="independent physical disk")
    args = parser.parse_args(argv)
    stage_token = supervisor.ADMISSION_STAGE.set("HOST_PREPARE")
    try:
        result = execute(args.mode, Path(__file__).absolute().parents[1], args.vhdx, args.fallback)
    except Exception as exc:
        stage = supervisor.ADMISSION_STAGE.get()
        try:
            stage = getattr(exc, "factor02_failure_stage", stage)
        except Exception:
            pass
        stage = stage if stage in supervisor.FAILURE_STAGES else "UNKNOWN"
        result = dict(status="HOLD", failure_stage=stage, **supervisor.safe_failure(exc, stage))
    finally:
        supervisor.ADMISSION_STAGE.reset(stage_token)
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "COMPLETE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
