"""Offline protection while host disk monitoring is not integrated."""

from pathlib import Path

import pytest

from scripts.diagnostics import factor_recovery_r6_runner as runner


@pytest.mark.parametrize("tier", ["S3", "S4"])
def test_host_disk_guard_blocks_before_admission_or_resources(tier, monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail("host disk gate must precede admission and resource checks")

    monkeypatch.setattr(runner, "validate_admission", unexpected)
    with pytest.raises(ValueError, match="R6_HOST_DISK_GUARD_UNAVAILABLE"):
        runner.preconnection({}, tier, Path("/workspace"), platform="linux", container=True,
                             cpu="200000 100000", memory=str(runner.MEMORY))
