"""OECD common reporting framework: the transcription and Puente's mapping to it.

Phase 1 acceptance (design section 12): each of the 29 OECD criteria has a page
reference. The counts checked below come from the paper's own text, so a
transcription error that drops or merges a row fails here.
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Any

import pytest

import schema_tools as st

CRITERIA = st.oecd_criteria()
MAPPING: dict[str, Any] = st.load_yaml(st.OECD_MAPPING)
ENTRIES: list[dict[str, Any]] = MAPPING["criteria"]


def test_all_29_criteria_are_transcribed_in_order() -> None:
    assert [c.number for c in CRITERIA] == list(range(1, 30))
    assert all(c.name and c.answer_format and c.sub_criteria for c in CRITERIA)


def test_every_criterion_has_page_references_in_both_tables() -> None:
    # Table 2.2 is on pp. 17-18 and Table B.1 on pp. 23-24.
    for c in CRITERIA:
        match = re.fullmatch(r"(\d+); (\d+)", c.pages)
        assert match, c.number
        assert int(match[1]) in {17, 18}, c.number
        assert int(match[2]) in {23, 24}, c.number


def test_mandatory_and_recurrent_counts_match_the_paper() -> None:
    # p. 15: seven mandatory criteria; 10 recurrent and 19 complementary.
    assert [c.number for c in CRITERIA if c.mandatory] == [1, 2, 3, 4, 7, 10, 11]
    assert sum(c.recurrent for c in CRITERIA) == 10


def test_dimension_sizes_match_box_2_2() -> None:
    # p. 16, Box 2.2.
    assert Counter(c.dimension for c in CRITERIA) == {
        "Incident metadata": 9,
        "Harm details": 4,
        "People & planet": 3,
        "Economic context": 4,
        "Data & input": 1,
        "AI model": 3,
        "Task & output": 2,
        "Other": 3,
    }


def test_mapping_covers_each_criterion_once_with_its_exact_name() -> None:
    assert [(e["number"], e["name"]) for e in ENTRIES] == [(c.number, c.name) for c in CRITERIA]


@pytest.mark.parametrize("entry", ENTRIES, ids=lambda e: str(e["number"]))
def test_mapping_entry_is_consistent(entry: dict[str, Any]) -> None:
    assert entry["status"] in MAPPING["statuses"]
    fields = st.all_fields()
    for path in entry["puente"]:
        assert path in fields, path
    if entry["status"] in {"mapped", "partial"}:
        assert entry["puente"]
    else:
        assert entry["puente"] == []
    if entry["status"] in {"partial", "withheld", "not_applicable"}:
        assert entry.get("note")


def _codes_of(path: str) -> list[str]:
    node = st.all_fields()[path].node
    enum = st.enum_of(node)
    if enum is not None:
        return enum
    keys = node["x-puente-taxonomy"]
    return sorted(st.taxonomy_codes(keys))


CROSSWALKS = [e for e in ENTRIES if "values" in e]


def test_crosswalks_exist_for_the_coded_criteria() -> None:
    assert [e["number"] for e in CROSSWALKS] == [3, 11, 14, 25]


@pytest.mark.parametrize("entry", CROSSWALKS, ids=lambda e: str(e["number"]))
def test_crosswalk_is_complete_and_lands_on_oecd_values(entry: dict[str, Any]) -> None:
    assert sorted(entry["values"]) == sorted(_codes_of(entry["values_from"]))
    allowed = {value.lower() for value in CRITERIA[entry["number"] - 1].values()}
    for code, targets in entry["values"].items():
        assert targets, code
        for target in targets:
            assert target.lower() in allowed, (code, target)


def test_submitter_identity_is_withheld() -> None:
    # Criterion 4 asks for the submitter's email and role; Puente never exports
    # the reporter's identity (rule H1).
    assert ENTRIES[3]["status"] == "withheld"


def test_unverified_items_are_flagged() -> None:
    # Severity definitions live in OECD[1], which has not been read.
    assert "TODO(VERIFY)" in ENTRIES[9]["note"]
