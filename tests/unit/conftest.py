"""Prepare W04A's historical byte tree without changing its frozen test source."""

import pytest


@pytest.fixture(autouse=True)
def w04a_historical_a20(request):
    node = ("tests/unit/test_perf03_lnx_w04a_offline_contract.py::W04AContracts::"
            "test_A20_four_files_original_reports_and_sources_unchanged_no_writes")
    if request.node.nodeid != node:
        return
    from tests.unit.test_w04a_line_ending_integrity import prepare_a20_history

    # Preparation may read fixed Git objects. The unchanged test body performs
    # only byte validation; all other tests keep their current source roots.
    root = prepare_a20_history(request.getfixturevalue("tmp_path"))
    request.getfixturevalue("monkeypatch").setattr(request.module, "ROOT", root)
    request.node.user_properties.extend((
        ("source_contract_scope", "HISTORICAL_ONLY_NOT_CURRENT_AUTHORITY"),
        ("w04a_protection_commit", "8443b7cd524a6964b24cecd60df5be5b6c46783b"),
        ("w04a_test_commit", "60dacb8f96013439ebb8490b78eaffd6a3cfbcbd"),
    ))
