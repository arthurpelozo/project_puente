"""Taxonomy files: shape, provenance and the VERIFY discipline for legal text."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

import schema_tools as st

FILES = sorted(st.TAXONOMY_DIR.glob("*.yaml"))

# CSET AI Harm Framework [I5], suggested categories as printed: tangible on
# p. 12, intangible on p. 13 of Hoffmann & Frase (2023).
CSET_CATEGORIES = {
    "harm to physical health or safety",
    "financial loss",
    "damage to property, infrastructure or the environment",
    "detrimental content",
    "bias and differential treatment",
    "violation of human or civil rights",
    "harm to democratic norms",
    "infringement of privacy",
}


def _all_terms(data: dict[str, Any]) -> list[dict[str, Any]]:
    if "terms" in data:
        return list(data["terms"])
    return [term for layer in data["layers"] for term in layer["terms"]]


def test_taxonomy_meta_schema_is_valid() -> None:
    Draft202012Validator.check_schema(st.load_json(st.TAXONOMY_SCHEMA))


@pytest.mark.parametrize("path", FILES, ids=[p.stem for p in FILES])
def test_file_matches_the_taxonomy_meta_schema(path: Path) -> None:
    data = st.load_yaml(path)
    errors = [e.message for e in st.taxonomy_validator().iter_errors(data)]
    assert errors == []
    assert data["taxonomy"] == path.stem


@pytest.mark.parametrize("path", FILES, ids=[p.stem for p in FILES])
def test_codes_are_unique(path: Path) -> None:
    data = st.load_yaml(path)
    groups = [data["terms"]] if "terms" in data else [layer["terms"] for layer in data["layers"]]
    for terms in groups:
        codes = [term["code"] for term in terms]
        assert len(codes) == len(set(codes))


@pytest.mark.parametrize("path", FILES, ids=[p.stem for p in FILES])
def test_term_sources_are_declared_by_the_file(path: Path) -> None:
    data = st.load_yaml(path)
    declared = {source.get("ref") for source in data["sources"]}
    for term in _all_terms(data):
        if "source" in term:
            assert term["source"]["ref"] in declared, term["code"]


def test_every_taxonomy_file_is_used_by_the_schema() -> None:
    used = set()
    for field in st.all_fields().values():
        keys = field.node.get("x-puente-taxonomy", [])
        for key in [keys] if isinstance(keys, str) else keys:
            used.add(key.partition("/")[0])
    assert used == {p.stem for p in FILES}


def test_neuro_layers_follow_the_design_chain() -> None:
    layers = st.taxonomies()["neuro_layers"]["layers"]
    assert [(layer["id"], layer["field"]) for layer in layers] == [
        ("L1", "signal_modality"),
        ("L2", "derived_features"),
        ("L3", "inferred_states"),
        ("L4", "downstream_uses"),
    ]
    for layer in layers:
        assert "unknown" in {term["code"] for term in layer["terms"]}, layer["id"]


def test_harm_sub_types_sit_under_a_listed_category() -> None:
    codes = st.taxonomy_codes("harm_types")
    for code in codes:
        parent, dot, _ = code.rpartition(".")
        if dot:
            assert parent in codes, code


def test_harm_types_carry_the_five_shelby_categories() -> None:
    # Shelby et al. [I4], sections 4.1 to 4.5.
    top = {code for code in st.taxonomy_codes("harm_types") if "." not in code}
    assert {
        "representational",
        "allocative",
        "quality_of_service",
        "interpersonal",
        "societal",
    } <= top


def test_cset_crosswalk_uses_only_printed_categories() -> None:
    for term in st.taxonomy_terms("harm_types"):
        if "cset" in term:
            assert term["cset"] in CSET_CATEGORIES, term["code"]


@pytest.mark.parametrize("name", ["harm_types", "rights_cl", "rights_iachr", "affected_groups"])
def test_lists_under_co_design_name_decision_d2(name: str) -> None:
    assert st.taxonomies()[name]["open_decision"] == "D2"


@pytest.mark.parametrize("name", ["rights_cl", "rights_iachr"])
def test_unverified_legal_text_is_marked_todo_verify(name: str) -> None:
    # Never invent the content of laws: cite the primary source or leave
    # TODO(VERIFY).
    for term in st.taxonomy_terms(name):
        assert isinstance(term.get("verified"), bool), term["code"]
        if term["verified"]:
            assert "TODO(VERIFY)" not in term["official_text"], term["code"]
        else:
            assert term["official_text"] == "TODO(VERIFY)", term["code"]
    for source in st.taxonomies()[name]["sources"]:
        if not source["verified"] and "url" in source:
            assert "TODO(VERIFY)" in source["note"]
