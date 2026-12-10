"""FACTOR-05 compare mode unit tests: single-variable factor_input_reuse_enabled
OFF vs ON with source_verify_optimization_enabled=ON, factor_cpu_optimization_enabled=ON,
and all other optimization/diagnostic flags fixed OFF."""

from types import SimpleNamespace as NS
from uuid import uuid4

import pytest

from scripts import factor02_measurement as meas
from scripts import factor02_runtime_contract as runtime
from scripts import factor02_wave_launcher as launcher


def _base_config(*, opt_mode="OFF", arm_index=1):
    return dict(
        wave_id=str(uuid4()),
        run_id=str(uuid4()),
        execution_mode="factor05-compare",
        optimization_mode=opt_mode,
        business_sha="a" * 40,
        harness_sha="a" * 40,
        source_fingerprint="b" * 64,
        app_id="1" * 64,
        pg_id="2" * 64,
        app_image=runtime.CANDIDATE_POLICY["APP"],
        pg_image=runtime.CANDIDATE_POLICY["PG"],
        scale="Small" if arm_index <= 6 else "Medium",
        output_name=f"arm-{arm_index}.json",
        marker=str(uuid4()),
        system_identifier="7717361563985838118",
        identity_host_dir="S:/tmp/id",
        source_host_dir="S:/work/project/ssh_stock",
        evidence_host_dir="S:/tmp/ev",
        pg_volume="factor02-vol",
        hard_deadline_epoch=9999999999.0,
        secret_host_dir="S:/tmp/sec",
        lease_name=f"lease-{arm_index}.json",
        physical_disks=["c" * 64, "c" * 64, "d" * 64],
        vhdx="S:/tmp/docker.vhdx",
    )


@pytest.mark.parametrize("opt_mode,expected_arm,expected_reuse", [
    ("OFF", "cpu", "false"),
    ("ON", "cpu-input-reuse", "true"),
])
def test_factor05_command_and_env_single_variable_isolation(
    opt_mode, expected_arm, expected_reuse
):
    cfg = _base_config(opt_mode=opt_mode, arm_index=2 if opt_mode == "ON" else 1)
    argv = runtime.command(cfg)
    env = runtime.app_environment(cfg)

    assert argv[argv.index("--arm") + 1] == expected_arm
    assert argv[argv.index("--source-verify-opt") + 1] == "ON"
    assert argv[argv.index("--factor-cpu-opt") + 1] == "ON"
    assert argv[argv.index("--factor-input-reuse-opt") + 1] == opt_mode

    # Single-variable isolation: source_verify & factor_cpu fixed ON; only input_reuse toggles.
    assert env["SOURCE_VERIFY_OPTIMIZATION_ENABLED"] == "true"
    assert env["FACTOR_CPU_OPTIMIZATION_ENABLED"] == "true"
    assert env["FACTOR_INPUT_REUSE_ENABLED"] == expected_reuse
    for off_key in (
        "RAW_PREFLIGHT_BATCH_ENABLED",
        "AB_MERGE_READ_ENABLED",
        "PERF_DIAGNOSTICS_ENABLED",
        "WORKER_DIAGNOSTICS_ENABLED",
    ):
        assert env[off_key] == "false"

    ident = runtime.identity_from_config(cfg).values()
    assert ident["execution_mode"] == "factor05-compare"
    assert ident["optimization_mode"] == opt_mode


@pytest.mark.parametrize("opt_mode,arm_name,reuse_env,expected_flag", [
    ("OFF", "cpu", "false", False),
    ("ON", "cpu-input-reuse", "true", True),
])
def test_factor05_measurement_configure_accepts_exact_single_variable_state(
    opt_mode, arm_name, reuse_env, expected_flag
):
    args = NS(
        optimized=False,
        biz03_once=False,
        profile=False,
        candidate_diagnostics=False,
        phase_file=None,
        source_verify_opt="ON",
        factor_cpu_opt="ON",
        factor_input_reuse_opt=opt_mode,
        implementation_sha="a" * 40,
        stocks=50,
        months=1,
        arm=arm_name,
        run_id=str(uuid4()),
        supervisor_lease="/evidence/lease-1.json",
    )
    env = {
        "SOURCE_VERIFY_OPTIMIZATION_ENABLED": "true",
        "FACTOR_CPU_OPTIMIZATION_ENABLED": "true",
        "FACTOR_INPUT_REUSE_ENABLED": reuse_env,
    }
    flags = meas.configure(args, env)
    assert flags["factor_cpu_optimization_enabled"] is True
    assert flags["factor_input_reuse_enabled"] is expected_flag
    assert flags["raw_preflight_batch_enabled"] is False
    assert flags["ab_merge_read_enabled"] is False
    assert flags["perf_diagnostics_enabled"] is False
    assert flags["worker_diagnostics_enabled"] is False


def test_factor05_measurement_configure_rejects_mismatched_controls():
    base_args = dict(
        optimized=False,
        biz03_once=False,
        profile=False,
        candidate_diagnostics=False,
        phase_file=None,
        source_verify_opt="ON",
        factor_cpu_opt="ON",
        factor_input_reuse_opt="ON",
        implementation_sha="a" * 40,
        stocks=50,
        months=1,
        arm="cpu-input-reuse",
        run_id=str(uuid4()),
        supervisor_lease="/evidence/lease-1.json",
    )
    # 1. factor_cpu_opt must stay fixed ON in factor05-compare.
    with pytest.raises(ValueError, match="F02_EXECUTION_CONFIG"):
        meas.configure(
            NS(**{**base_args, "factor_cpu_opt": "OFF"}),
            {
                "SOURCE_VERIFY_OPTIMIZATION_ENABLED": "true",
                "FACTOR_CPU_OPTIMIZATION_ENABLED": "false",
                "FACTOR_INPUT_REUSE_ENABLED": "true",
            },
        )
    # 2. source_verify_opt must stay fixed ON in factor05-compare.
    with pytest.raises(ValueError, match="F02_EXECUTION_CONFIG"):
        meas.configure(
            NS(**{**base_args, "source_verify_opt": "OFF"}),
            {
                "SOURCE_VERIFY_OPTIMIZATION_ENABLED": "false",
                "FACTOR_CPU_OPTIMIZATION_ENABLED": "true",
                "FACTOR_INPUT_REUSE_ENABLED": "true",
            },
        )
    # 3. Mismatched arm vs factor_input_reuse_opt rejected.
    with pytest.raises(ValueError, match="F02_EXECUTION_CONFIG"):
        meas.configure(
            NS(**{**base_args, "arm": "cpu"}),
            {
                "SOURCE_VERIFY_OPTIMIZATION_ENABLED": "true",
                "FACTOR_CPU_OPTIMIZATION_ENABLED": "true",
                "FACTOR_INPUT_REUSE_ENABLED": "true",
            },
        )
    # 4. Mismatched env vs factor_input_reuse_opt rejected.
    with pytest.raises(ValueError, match="F02_EXECUTION_CONFIG"):
        meas.configure(
            NS(**base_args),
            {
                "SOURCE_VERIFY_OPTIMIZATION_ENABLED": "true",
                "FACTOR_CPU_OPTIMIZATION_ENABLED": "true",
                "FACTOR_INPUT_REUSE_ENABLED": "false",
            },
        )
    # 5. Non-compare mode still refuses --arm cpu-input-reuse.
    with pytest.raises(ValueError, match="F02_COMPARISON_NOT_AUTHORIZED"):
        meas.configure(
            NS(**{**base_args, "factor_cpu_opt": None, "factor_input_reuse_opt": None}),
            {"SOURCE_VERIFY_OPTIMIZATION_ENABLED": "true"},
        )
    # 6. Balanced 12-arm alternating schedule preserved (Small OFF/ON,ON/OFF,OFF/ON;
    #    Medium ON/OFF,OFF/ON,ON/OFF).
    assert launcher.FACTOR03_ARMS == (
        ("Small", "OFF"), ("Small", "ON"),
        ("Small", "ON"), ("Small", "OFF"),
        ("Small", "OFF"), ("Small", "ON"),
        ("Medium", "ON"), ("Medium", "OFF"),
        ("Medium", "OFF"), ("Medium", "ON"),
        ("Medium", "ON"), ("Medium", "OFF"),
    )


def test_factor05_production_defaults_remain_false():
    from app.core.config import Settings

    settings = Settings(_env_file=None)
    assert settings.factor_input_reuse_enabled is False
    assert settings.factor_cpu_optimization_enabled is False
    assert settings.source_verify_optimization_enabled is False
    assert settings.raw_preflight_batch_enabled is False
    assert settings.ab_merge_read_enabled is False
