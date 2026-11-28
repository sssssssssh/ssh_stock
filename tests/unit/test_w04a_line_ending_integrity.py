"""Exact LF/CRLF frozen bytes, including all 18 reports and protected paths."""

import hashlib
import re
import stat
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from tests.unit import test_perf03_lnx_w04a_offline_contract as w

# Preparation provenance, checked against all 18 pre-existing LF/CRLF pins.
# These blobs were individually verified in this commit, not inferred from HEAD.
HISTORICAL_BLOBS = {
    "docs/acceptance/BIZ_PERF_03_A_R1_LNX_W03_PREFLIGHT.md": (
        "361e3f19b0bc6e5daabd24a9b1de8eb4666fed22"),
    "docs/acceptance/BIZ_PERF_03_A_R1_LNX_W04_READINESS.md": (
        "0a6f849df4f5913c60e749fb9a5d42ec93b9a1e0"),
    "AGENTS.md": "24b8a892871661dfd4b1c11a944e8bb83cf6010d",
    "PROJECT_CHARTER.md": "69a214d903deb83b6a3ac606e70114dc736ecfc9",
    "PROJECT_STATUS.md": "fc741e5d9938d16a38ee2161bdec7197807e6cd3",
    "PROJECT_ROADMAP.md": "aa609dec14d307fc861cc187244e816e162e04aa",
    "DECISION_LOG.md": "b459a19e1a7d24cf2158403831fdd6115fb12f8f",
    "docs/tasks/README.md": "f76fc43daaedc70f6d9379d07062fb4cc7d978e9",
    "backend/app/models/market_data.py": "56ea835f28e289dc165717639b20bcecf3015e61",
    "backend/app/models/job.py": "36918fcb92d34d430dcc2a7f359c2fbdb49ebf7e",
    "backend/app/models/data_publication.py": "36eca6f02b6173ec136487554b69a88235db73a9",
    "backend/app/models/data_schedule.py": "6722f487ec11726673706837ffa5c7216e1a7bf9",
    "tests/integration/test_business_recalc_performance.py": (
        "3e6be63279a8f944f075fac0637a50c953c86632"),
    "tests/integration/test_perf03_root_diagnostics.py": "1bedec6bf9974b00c47bf63b2ee5733e8ac8231a",
    "scripts/business_recalc_measure.py": "782e45ba53c8de8df0d12ffa84c219855316cfda",
    "config/strategy.yaml": "2d4fe1ea25feb05a508161ff87409e70e48a3817",
    "requirements-biz-perf-linux-py312-v1.lock": "121cb63ee81bdbb61ffb1070ef627dcfbce4562c",
    "scripts/perf03_lnx_hard_watchdog.py": "857e12fcd35fc54cb29cd1ec2ea43db1ba5e5b33",
}


def prepare_history(destination):
    """Git is permitted only here, before exercising the byte-only validator."""
    from scripts.business_source_contract import git

    assert set(HISTORICAL_BLOBS) == set(w.FROZEN_CONTENT)
    assert git(w.ROOT, "rev-parse", w.PROTECTION_BASELINE + "^{commit}").decode().strip() == (
        w.PROTECTION_BASELINE)
    for relative, blob in HISTORICAL_BLOBS.items():
        entry = git(w.ROOT, "ls-tree", "-z", w.PROTECTION_BASELINE, "--", relative)
        assert entry == ("100644 blob " + blob + "\t" + relative + "\0").encode()
        raw = git(w.ROOT, "cat-file", "blob", blob)
        assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == blob
        assert hashlib.sha256(raw).hexdigest() == w.FROZEN_CONTENT[relative][0]
        assert hashlib.sha256(raw.replace(b"\n", b"\r\n")).hexdigest() == (
            w.FROZEN_CONTENT[relative][1])
        target = Path(destination) / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    return Path(destination)


def assert_current_governance(root, historical_root):
    """Validate maintained documents separately; old decisions remain verbatim."""
    texts = {}
    for relative in ("PROJECT_STATUS.md", "DECISION_LOG.md", "docs/tasks/README.md"):
        # read_safe rejects linked ancestors and non-regular files without Git.
        raw = w.c.read_safe(root, relative)
        assert not raw.startswith(b"\xef\xbb\xbf") and b"\0" not in raw
        raw = raw.replace(b"\r\n", b"\n")
        assert b"\r" not in raw
        text = texts[relative] = raw.decode("utf-8")
        assert re.search(r"(?m)^# .+", text)
        for link in re.findall(r"\]\(([^)]+)\)", text):
            if "://" in link:
                continue
            name, _, anchor = link.partition("#")
            target = (Path(root) / relative).parent / name if name else Path(root) / relative
            assert target.resolve().is_relative_to(Path(root).resolve())
            assert target.is_file(), "W04A_CURRENT_REFERENCE_MISSING"
            if anchor:
                target_text = target.read_text(encoding="utf-8")
                anchors = set(re.findall(r'<a id="([^"]+)"', target_text))
                for heading in re.findall(r"(?m)^#+ (.+)$", target_text):
                    anchors.add(re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-"))
                assert anchor in anchors, "W04A_CURRENT_ANCHOR_MISSING"
    status = texts["PROJECT_STATUS.md"].split("## 历史状态与接续记录", 1)[0]
    task = texts["docs/tasks/README.md"].split("## 历史任务与接续原文", 1)[0]
    for text in (status, task):
        for gate, state in (("S3/S4", "BLOCKED"), ("W05", "HOLD_REAL_EXECUTION"),
                            ("C2", "NOT_ADMITTED")):
            first = re.search(re.escape(gate) + r"[^\n。；]{0,60}", text)
            assert first and state in first.group(), "W04A_CURRENT_GATE_MISSING"
        assert "PERFORMANCE_OPEN" in text, "W04A_CURRENT_GATE_MISSING"
    task_ids = []
    for text in (status, task):
        # Only the explicit maintained entry is authoritative, never an old ID
        # mentioned in prose, a heading, or the historical sections below it.
        entries = re.findall(r"(?m)^唯一任务：.*$", text)
        if len(entries) != 1:
            raise AssertionError("W04A_CURRENT_TASK_POINTER_REQUIRED")
        pointer = re.match(r"唯一任务：\*\*([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\*\*。", entries[0])
        if pointer is None:
            raise AssertionError("W04A_CURRENT_TASK_POINTER_REQUIRED")
        task_ids.append(pointer.group(1))
    if task_ids[0] != task_ids[1]:
        raise AssertionError("W04A_CURRENT_TASK_MISMATCH")
    old = (Path(historical_root) / "DECISION_LOG.md").read_text(encoding="utf-8")
    for section in re.split(r"(?m)(?=^## DEC-)", old)[1:]:
        section = section.split("## 新决策模板", 1)[0].strip()
        if section not in texts["DECISION_LOG.md"]:
            raise AssertionError("W04A_HISTORICAL_DECISION_CHANGED")



PATHS = tuple(w.FROZEN_CONTENT)
HISTORICAL_ROOT = None


@pytest.fixture(scope="module", autouse=True)
def prepared_history(tmp_path_factory):
    """Git materialization precedes every test, including the no-runtime-Git test."""
    global HISTORICAL_ROOT
    HISTORICAL_ROOT = prepare_history(tmp_path_factory.mktemp("w04a-history"))
    yield
    HISTORICAL_ROOT = None


def original(relative):
    # Validate the pinned historical checkout, independently of current documents.
    w.assert_frozen_file(HISTORICAL_ROOT, relative)
    raw = (HISTORICAL_ROOT / relative).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest == w.FROZEN_CONTENT[relative][1]:
        raw = raw.replace(b"\r\n", b"\n")  # Validated fixture construction ONLY.
    assert hashlib.sha256(raw).hexdigest() == w.FROZEN_CONTENT[relative][0]
    return raw


def write(root, relative, raw):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return path


@pytest.mark.parametrize("relative", PATHS)
@pytest.mark.parametrize("crlf", [False, True], ids=["A01-LF", "A02-CRLF"])
def test_fixed_representation_accepts_only_reviewed_hash(tmp_path, relative, crlf):
    raw = original(relative)
    if crlf:
        raw = raw.replace(b"\n", b"\r\n")
    write(tmp_path, relative, raw)
    assert w.assert_frozen_file(tmp_path, relative) == w.FROZEN_CONTENT[relative][int(crlf)]


@pytest.mark.parametrize("mutation", [
    "mixed", "mixed-reverse", "character", "insert-space", "delete-space",
    "extra-newline", "missing-newline", "bom", "nul", "unexpected-cr",
])
def test_A03_A07_any_noncanonical_bytes_rejected_for_all_18(tmp_path, mutation):
    for relative in PATHS:
        raw = original(relative)
        assert raw.count(b"\n") > 1 and raw.endswith(b"\n") and b" " in raw
        match mutation:
            case "mixed":
                changed = raw.replace(b"\n", b"\r\n", 1)
            case "mixed-reverse":
                changed = raw.replace(b"\n", b"\r\n").replace(b"\r\n", b"\n", 1)
            case "character":
                index = next(i for i, value in enumerate(raw) if 65 <= value <= 90)
                changed = raw[:index] + bytes([65 if raw[index] != 65 else 66]) + raw[index+1:]
            case "insert-space":
                changed = raw.replace(b" ", b"  ", 1)
            case "delete-space":
                changed = raw.replace(b" ", b"", 1)
            case "extra-newline":
                changed = raw + b"\n"
            case "missing-newline":
                changed = raw[:-1]
            case "bom":
                changed = b"\xef\xbb\xbf" + raw
            case "nul":
                changed = b"\x00" + raw[1:]
            case "unexpected-cr":
                changed = b"\r" + raw
        write(tmp_path, relative, changed)
        with pytest.raises(AssertionError, match="^W04A_FROZEN_CONTENT_MISMATCH$"):
            w.assert_frozen_file(tmp_path, relative)


def test_A08_symlinks_rejected_even_when_target_bytes_match(tmp_path, monkeypatch, record_property):
    for index, relative in enumerate(PATHS):
        target = write(tmp_path, "target-" + str(index), original(relative))
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with monkeypatch.context() as context:
            try:
                path.symlink_to(target)
            except OSError as error:
                if getattr(error, "winerror", None) != 1314:
                    raise
                record_property("w04a_symlink_os_capability", "UNAVAILABLE_WINDOWS_PRIVILEGE")
                # Exercise the same rejection branch without requiring OS privilege.
                original_stat = Path.lstat
                context.setattr(Path, "lstat", lambda self, target=path, reader=original_stat, **kw:
                    SimpleNamespace(st_mode=stat.S_IFLNK) if self == target
                    else reader(self, **kw))
            with pytest.raises(AssertionError, match="^W04A_FROZEN_REGULAR_FILE_REQUIRED$"):
                w.assert_frozen_file(tmp_path, relative)


@pytest.mark.parametrize("crlf", [False, True])
def test_original_helper_works_for_all_18_checkout_representations(tmp_path, monkeypatch, crlf):
    baselines = {relative: original(relative) for relative in PATHS}
    for relative, raw in baselines.items():
        write(tmp_path, relative, raw.replace(b"\n", b"\r\n") if crlf else raw)
    monkeypatch.setattr(sys.modules[__name__], "HISTORICAL_ROOT", tmp_path)
    for relative, raw in baselines.items():
        assert original(relative) == raw


def test_symlink_privilege_failure_still_executes_all_rejection_assertions(tmp_path, monkeypatch):
    def denied(*a, **k):
        error = PermissionError("SIMULATED_WINDOWS_PRIVILEGE")
        error.winerror = 1314
        raise error
    monkeypatch.setattr(Path, "symlink_to", denied)
    observations = []
    test_A08_symlinks_rejected_even_when_target_bytes_match(
        tmp_path, monkeypatch, lambda k, v: observations.append((k, v)))
    assert len(observations) == 18
    assert all(v == "UNAVAILABLE_WINDOWS_PRIVILEGE" for _, v in observations)


def test_missing_directory_unknown_path_fail_closed(tmp_path):
    relative = PATHS[0]
    with pytest.raises(FileNotFoundError):
        w.assert_frozen_file(tmp_path, relative)
    (tmp_path / relative).mkdir(parents=True)
    with pytest.raises(AssertionError, match="^W04A_FROZEN_REGULAR_FILE_REQUIRED$"):
        w.assert_frozen_file(tmp_path, relative)
    with pytest.raises(AssertionError, match="^W04A_UNREGISTERED_FROZEN_PATH$"):
        w.assert_frozen_file(tmp_path, "unknown.py")


def test_A09_all_paths_and_historical_anchors_preserved_without_runtime_git(tmp_path, monkeypatch):
    assert len(PATHS) == 18
    assert set(PATHS) == set(w.PROTECTED) | set(w.REPORTS)
    assert len(w.PROTECTED) == 16 and len(w.REPORTS) == 2
    assert w.PROTECTION_BASELINE == "8443b7cd524a6964b24cecd60df5be5b6c46783b"
    monkeypatch.setattr("subprocess.check_output", lambda *a, **k: pytest.fail("runtime Git"))
    for relative, historical in (w.PROTECTED | w.REPORTS).items():
        assert historical in w.FROZEN_CONTENT[relative]
        write(tmp_path, relative, original(relative))
        w.assert_frozen_file(tmp_path, relative)


def test_current_document_updates_preserve_history_and_tampering_still_fails(
    tmp_path, monkeypatch,
):
    for relative in ("PROJECT_STATUS.md", "DECISION_LOG.md", "docs/tasks/README.md"):
        raw = (w.ROOT / relative).read_bytes()
        write(tmp_path, relative, raw + "\n审阅进度：合法追加说明。\n".encode())
    # References resolve in the real checkout; maintain the same document paths
    # while injecting only the three updated documents, never historical bytes.
    original_read = w.c.read_safe

    def updated(root, relative):
        raw = original_read(root, relative)
        replacement = tmp_path / relative
        return replacement.read_bytes() if replacement.is_file() else raw

    monkeypatch.setattr(w.c, "read_safe", updated)
    monkeypatch.setattr("subprocess.check_output", lambda *a, **k: pytest.fail("runtime Git"))
    assert_current_governance(w.ROOT, HISTORICAL_ROOT)
    for relative in PATHS:
        w.assert_frozen_file(HISTORICAL_ROOT, relative)
    write(tmp_path, "history/PROJECT_STATUS.md", original("PROJECT_STATUS.md") + b" ")
    with pytest.raises(AssertionError, match="^W04A_FROZEN_CONTENT_MISMATCH$"):
        w.assert_frozen_file(tmp_path / "history", "PROJECT_STATUS.md")


def test_current_documents_cannot_rewrite_historical_decisions(tmp_path, monkeypatch):
    target = w.ROOT / "DECISION_LOG.md"
    original_read = w.c.read_safe
    old = (HISTORICAL_ROOT / "DECISION_LOG.md").read_text(encoding="utf-8")
    heading = next(line for line in old.splitlines() if line.startswith("## DEC-"))
    changed = target.read_bytes().replace(heading.encode(), b"## DEC-TAMPERED", 1)
    monkeypatch.setattr(w.c, "read_safe", lambda root, relative:
                        changed if relative == "DECISION_LOG.md" else original_read(root, relative))
    with pytest.raises(AssertionError, match="^W04A_HISTORICAL_DECISION_CHANGED$"):
        assert_current_governance(w.ROOT, HISTORICAL_ROOT)



def prepare_a20_history(destination):
    """Add the four original deliverables from their existing six-file identity."""
    from scripts.business_source_contract import git
    from tests.unit import test_r1_real_root_protocol as approved

    root = prepare_history(destination)
    commit = "60dacb8f96013439ebb8490b78eaffd6a3cfbcbd"
    assert approved.CURRENT_APPROVED_SOURCE_VERSION == commit
    for relative in w.NEW_FILES:
        assert git(w.ROOT, "ls-tree", "-z", commit, "--", relative).startswith(b"100644 blob ")
        raw = git(w.ROOT, "show", commit + ":" + relative)
        assert hashlib.sha256(raw).hexdigest() == (
            approved.CURRENT_APPROVED_SOURCE_HASHES[relative][0])
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return root


def test_current_governance_validates_independently_of_original_six_bytes():
    assert_current_governance(w.ROOT, HISTORICAL_ROOT)


def replace_current_tasks(monkeypatch, replacements):
    original_read = w.c.read_safe

    def updated(root, relative):
        raw = original_read(root, relative)
        if relative not in replacements:
            return raw
        text, count = re.subn(
            r"(?m)^唯一任务：\*\*[^\n*]+\*\*。",
            replacements[relative], raw.decode("utf-8"), count=1,
        )
        assert count == 1
        return text.encode("utf-8")

    monkeypatch.setattr(w.c, "read_safe", updated)


@pytest.mark.parametrize("task_id", ["BIZ-PERF-FACTOR-01", "GOV-20261201-001"])
def test_current_task_can_change_without_changing_history_or_gates(monkeypatch, task_id):
    replace_current_tasks(monkeypatch, {
        name: f"唯一任务：**{task_id}**。"
        for name in ("PROJECT_STATUS.md", "docs/tasks/README.md")
    })
    assert_current_governance(w.ROOT, HISTORICAL_ROOT)
    for relative in PATHS:
        w.assert_frozen_file(HISTORICAL_ROOT, relative)


def test_current_task_mismatch_rejected_despite_shared_historical_ids(monkeypatch):
    # Both maintained documents retain the same old SIMPLIFY IDs in history.
    replace_current_tasks(monkeypatch, {
        "PROJECT_STATUS.md": "唯一任务：**BIZ-PERF-FACTOR-01**。",
        "docs/tasks/README.md": "唯一任务：**BIZ-PERF-FACTOR-02**。",
    })
    with pytest.raises(AssertionError, match="^W04A_CURRENT_TASK_MISMATCH$"):
        assert_current_governance(w.ROOT, HISTORICAL_ROOT)


@pytest.mark.parametrize("relative", ["PROJECT_STATUS.md", "docs/tasks/README.md"])
def test_missing_explicit_current_task_cannot_use_historical_id(monkeypatch, relative):
    replace_current_tasks(monkeypatch, {relative: "历史任务：**GP-G03-SIMPLIFY-02-R1**。"})
    with pytest.raises(AssertionError, match="^W04A_CURRENT_TASK_POINTER_REQUIRED$"):
        assert_current_governance(w.ROOT, HISTORICAL_ROOT)


def test_original_a20_body_has_no_runtime_git(tmp_path, monkeypatch):
    root = prepare_a20_history(tmp_path)
    monkeypatch.setattr(w, "ROOT", root)
    monkeypatch.setattr("subprocess.check_output", lambda *a, **k: pytest.fail("runtime Git"))
    case = w.W04AContracts(
        "test_A20_four_files_original_reports_and_sources_unchanged_no_writes")
    case.test_A20_four_files_original_reports_and_sources_unchanged_no_writes()
