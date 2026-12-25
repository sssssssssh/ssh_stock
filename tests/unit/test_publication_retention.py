"""Unit tests for controlled terminal data_publication_row retention purge."""

from __future__ import annotations

import pytest
from app.cli import cli
from app.services.publication_retention import (
    MAX_BATCH_SIZE,
    _normalize_states,
    purge_terminal_publication_rows,
)
from typer.testing import CliRunner


def test_normalize_states_rejects_preparing_and_empty():
    assert _normalize_states(["aborted", "PUBLISHED", "ABORTED"]) == ("ABORTED", "PUBLISHED")
    with pytest.raises(ValueError, match="PURGE_STATES_REQUIRED"):
        _normalize_states([])
    with pytest.raises(ValueError, match="PURGE_INVALID_STATES:PREPARING"):
        _normalize_states(["PREPARING"])
    with pytest.raises(ValueError, match="PURGE_INVALID_STATES:UNKNOWN"):
        _normalize_states(["ABORTED", "UNKNOWN"])


def test_purge_rejects_invalid_batch_size_and_negative_keep():
    with pytest.raises(ValueError, match="PURGE_BATCH_SIZE_OUT_OF_RANGE"):
        purge_terminal_publication_rows(None, batch_size=0)
    with pytest.raises(ValueError, match="PURGE_BATCH_SIZE_OUT_OF_RANGE"):
        purge_terminal_publication_rows(None, batch_size=MAX_BATCH_SIZE + 1)
    with pytest.raises(ValueError, match="KEEP_PUBLISHED_LATEST_NEGATIVE"):
        purge_terminal_publication_rows(None, keep_published_latest=-1)


def test_cli_publication_row_purge_requires_confirm(monkeypatch):
    def unsafe_connection(*args, **kwargs):
        raise AssertionError("unconfirmed command connected to a database")

    monkeypatch.setattr("app.cli.SessionLocal", unsafe_connection)
    runner = CliRunner()
    result = runner.invoke(cli, ["publication-row-purge"])
    assert result.exit_code == 2
