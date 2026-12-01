"""Safe CI assertion location contract; no PG17, worker, or network."""

import hashlib
from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts import a42331_pytest_safety as safety

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "tests/integration/test_a4233_observer_pg17.py"


def fake_case(line, *, nodeid=safety._SAFE_OBSERVER_NODEID, error=AssertionError,
              function=safety._SAFE_OBSERVER_FUNCTION, path=TARGET):
    entry = SimpleNamespace(
        lineno=line - 1,
        path=path,
        frame=SimpleNamespace(code=SimpleNamespace(co_name=function)),
    )
    item = SimpleNamespace(nodeid=nodeid)
    call = SimpleNamespace(excinfo=SimpleNamespace(type=error, traceback=[entry]))
    return item, call


@pytest.mark.parametrize(("line", "expected"), [
    (128, "A_TABLE_PRIVILEGE"),
    (131, "B_ROLE_ATTRIBUTES"),
    (135, "C_OBSERVER_STATUS"),
    (134, "UNKNOWN"),
    (129, "UNKNOWN"),
])
def test_reviewed_assertion_line_maps_only_to_finite_site(line, expected):
    assert safety.safe_assertion_site(*fake_case(line)) == expected


def test_target_source_matches_reviewed_git_blob():
    raw = TARGET.read_bytes().replace(b"\r\n", b"\n")
    header = ("blob " + str(len(raw)) + "\0").encode("ascii")
    assert hashlib.sha1(header + raw).hexdigest() == safety._SAFE_OBSERVER_BLOB


@pytest.mark.parametrize("changes", [
    {"nodeid": "tests/unit/test_secret.py::test_fail"},
    {"error": RuntimeError},
    {"function": "wrong_test_function"},
    {"path": ROOT / "tests/unit/test_a42331_ci_evidence.py"},
])
def test_wrong_target_is_always_unknown(changes):
    assert safety.safe_assertion_site(*fake_case(128, **changes)) == "UNKNOWN"


def test_no_traceback_or_source_drift_stays_unknown(monkeypatch):
    item, call = fake_case(128)
    call.excinfo.traceback = []
    assert safety.safe_assertion_site(item, call) == "UNKNOWN"
    item, call = fake_case(128)
    monkeypatch.setattr(safety, "_SAFE_OBSERVER_BLOB", "0" * 40)
    assert safety.safe_assertion_site(item, call) == "UNKNOWN"


def test_terminal_summary_prints_only_preapproved_label():
    printed = []
    reporter = SimpleNamespace(write_line=printed.append)
    try:
        safety.ERRORS[:] = [
            {"assertion_site": "B_ROLE_ATTRIBUTES", "error_type": "AssertionError"},
            {"assertion_site": "private password SQL", "error_type": "AssertionError"},
            {"assertion_site": "UNKNOWN", "error_type": "AssertionError"},
        ]
        safety.pytest_terminal_summary(reporter)
        assert printed == ["A42331_SAFE_ASSERTION_SITE=B_ROLE_ATTRIBUTES"]
    finally:
        safety.ERRORS.clear()


MOCK_TARGET = ROOT / "tests/unit/test_perf03_lnx_offline_supervisor.py"
MOCK_FUNCTION = "test_all_failure_scenarios_fail_closed_and_reap_owned_child"
MOCK_SCENARIOS = (
    "bad_json", "bad_order", "cleanup_failure", "cleanup_hang", "crash", "early_complete",
    "native_exit", "no_progress", "no_report", "nonzero", "oversize", "root_hang",
    "setup_hang", "wrong_sha",
)


def mock_case(line, scenario="native_exit", **kwargs):
    options = dict(nodeid=f"tests/unit/test_perf03_lnx_offline_supervisor.py::"
                   f"{MOCK_FUNCTION}[{scenario}]", function=MOCK_FUNCTION, path=MOCK_TARGET)
    options.update(kwargs)
    return fake_case(line, **options)


@pytest.mark.parametrize("scenario", MOCK_SCENARIOS)
@pytest.mark.parametrize(("line", "label"), [
    (44, "MOCK_FAILURE_PHASE"), (45, "MOCK_FIRST_FAILURE"), (46, "MOCK_CHILD_REAPED"),
    (47, "MOCK_CHILD_COUNT_OR_EXIT"), (48, "MOCK_AUTHORIZATION"),
    (50, "MOCK_PREFIX_PHASE"), (51, "MOCK_PREFIX_REAPED"),
])
def test_mock_exact_parameter_and_assertion_whitelist(scenario, line, label):
    assert safety.safe_assertion_site(*mock_case(line, scenario)) == label


def test_mock_source_matches_fixed_reviewed_blob():
    raw = MOCK_TARGET.read_bytes().replace(b"\r\n", b"\n")
    header = ("blob " + str(len(raw)) + "\0").encode("ascii")
    assert hashlib.sha1(header + raw).hexdigest() == safety._SAFE_MOCK_BLOB
    assert safety._SAFE_MOCK_NODEIDS == {
        f"tests/unit/test_perf03_lnx_offline_supervisor.py::{MOCK_FUNCTION}[{s}]"
        for s in MOCK_SCENARIOS
    }


@pytest.mark.parametrize("scenario", ["success", "unknown", "native_exit-secret", "", "TOKEN"])
def test_mock_unregistered_parameter_stays_unknown(scenario):
    assert safety.safe_assertion_site(*mock_case(46, scenario)) == "UNKNOWN"


@pytest.mark.parametrize("changes", [
    {"error": RuntimeError}, {"error": ValueError}, {"function": "another_function"},
    {"path": TARGET}, {"nodeid": "tests/unit/secret.py::test_password"},
])
def test_mock_unknown_identity_or_exception_stays_unknown(changes):
    assert safety.safe_assertion_site(*mock_case(46, **changes)) == "UNKNOWN"


def test_mock_tampered_source_and_unknown_assertion_fail_closed(monkeypatch):
    assert safety.safe_assertion_site(*mock_case(49)) == "UNKNOWN"
    item, call = mock_case(46)
    call.excinfo.traceback = []
    assert safety.safe_assertion_site(item, call) == "UNKNOWN"
    read = Path.read_bytes
    monkeypatch.setattr(Path, "read_bytes",
                        lambda p: read(p) + b" " if p == MOCK_TARGET else read(p))
    assert safety.safe_assertion_site(*mock_case(46)) == "UNKNOWN"


def test_mock_exception_text_and_locals_are_never_read_or_printed():
    class Secret:
        def __str__(self):
            pytest.fail("exception text must not be read")

    item, call = mock_case(46)
    call.excinfo.value = AssertionError(Secret())
    call.excinfo.traceback[0].frame.locals = {"password": "never-export"}
    assert safety.safe_assertion_site(item, call) == "MOCK_CHILD_REAPED"
    printed = []
    try:
        safety.ERRORS[:] = [
            {"assertion_site": "MOCK_CHILD_REAPED"},
            {"assertion_site": "password TOKEN SQL"},
            {"assertion_site": "UNKNOWN"},
        ]
        safety.pytest_terminal_summary(SimpleNamespace(write_line=printed.append))
        assert printed == ["A42331_SAFE_ASSERTION_SITE=MOCK_CHILD_REAPED"]
    finally:
        safety.ERRORS.clear()
