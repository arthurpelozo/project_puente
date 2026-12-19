"""Puente Incident Record v0.1: schemas, examples and the second validation pass.

Phase 1 acceptance (design section 12): every example validates or fails as
expected. "As expected" is strict here: an invalid example must fail for the
one reason recorded in expected-errors.json and for nothing else, so an
example cannot pass the test by being broken in some unrelated way.
"""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

import schema_tools as st

EXAMPLES = st.SCHEMA_DIR / "examples"
VALID = sorted((EXAMPLES / "valid").glob("*.json"))
MANIFEST = EXAMPLES / "invalid" / "expected-errors.json"
INVALID = sorted(p for p in (EXAMPLES / "invalid").glob("*.json") if p != MANIFEST)
EXPECTED: dict[str, dict[str, str]] = st.load_json(MANIFEST)

VISIBILITY_LEVELS = {"public", "restricted", "internal"}


def _ids(paths: list[Path]) -> list[str]:
    return [p.stem for p in paths]


# --- schema files ----------------------------------------------------------


@pytest.mark.parametrize("schema", [st.core_schema(), st.neuro_schema()], ids=["core", "neuro"])
def test_schema_is_valid_json_schema_2020_12(schema: dict[str, Any]) -> None:
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    Draft202012Validator.check_schema(schema)


def test_core_refers_to_the_extension_by_its_id() -> None:
    core_base = st.core_schema()["$id"].rsplit("/", 1)[0]
    reference = st.core_schema()["properties"]["x-puente-neuro"]["$ref"]
    assert f"{core_base}/{reference}" == st.neuro_schema()["$id"]


def test_schema_versions_agree_with_file_names() -> None:
    assert st.core_schema()["properties"]["schema_version"]["const"] == "0.1.0"
    assert st.neuro_schema()["properties"]["extension_version"]["const"] == "0.1.0"
    assert st.CORE_SCHEMA.name.endswith(".v0.1.schema.json")
    assert st.NEURO_SCHEMA.name.endswith(".v0.1.schema.json")


# --- examples --------------------------------------------------------------


def test_there_are_examples_of_both_kinds() -> None:
    assert len(VALID) >= 4
    assert len(INVALID) >= 10


@pytest.mark.parametrize("path", VALID, ids=_ids(VALID))
def test_valid_example_passes_both_passes(path: Path) -> None:
    assert st.problems(st.load_json(path)) == []


@pytest.mark.parametrize("path", INVALID, ids=_ids(INVALID))
def test_invalid_example_fails_for_exactly_the_stated_reason(path: Path) -> None:
    expected = EXPECTED[path.name]
    found = [(p.pointer, p.keyword) for p in st.problems(st.load_json(path))]
    assert found == [(expected["pointer"], expected["keyword"])], expected["why"]


def test_manifest_lists_every_invalid_example_and_nothing_else() -> None:
    assert set(EXPECTED) == {p.name for p in INVALID}
    assert all(entry["why"] for entry in EXPECTED.values())


@pytest.mark.parametrize("path", VALID + INVALID, ids=_ids(VALID + INVALID))
def test_example_says_it_is_fictional(path: Path) -> None:
    # Examples are fictional and say so.
    assert st.load_json(path).get("x-fictional") is True


def test_valid_examples_cover_the_neuro_extension_and_a_terminal_state() -> None:
    records = [st.load_json(p) for p in VALID]
    assert any("x-puente-neuro" in r for r in records)
    assert any(r["evidence_tier"] == "duplicate" for r in records)
    assert any(r["evidence_tier"] == "T0" for r in records)


# --- visibility and contact data -----------------------------------------------


def test_every_field_declares_its_visibility() -> None:
    missing = [
        path
        for path, field in st.all_fields().items()
        if field.node.get("x-puente-visibility") not in VISIBILITY_LEVELS
    ]
    assert missing == []
    for pattern in st.core_schema()["patternProperties"].values():
        assert pattern["x-puente-visibility"] == "internal"


def test_internal_blocks_hold_only_internal_fields() -> None:
    for path, field in st.all_fields().items():
        if path.startswith(("internal_only", "tier_history", "duplicate_of")):
            assert field.node["x-puente-visibility"] == "internal", path


def test_product_and_organization_fields_are_never_public() -> None:
    # Rule H4 is enforced by the exporter (Phase 5); the schema makes sure the
    # exporter can tell which fields name a product or an organization.
    for path, field in st.all_fields().items():
        if path.startswith(("products", "organizations", "public_sources")) or path.endswith(
            ("product_ref", "organization_ref", "third_party_recipients")
        ):
            assert field.node["x-puente-visibility"] != "public", path


CONTACT_WORDS = {
    "email",
    "mail",
    "phone",
    "telefono",
    "address",
    "direccion",
    "rut",
    "contact",
    "contacto",
    "birth",
    "nacimiento",
    "ip",
    "agent",
    "passport",
    "identity",
}


def test_record_has_no_field_for_contact_or_identity_data() -> None:
    # Contact data lives only in the vault, encrypted (rule H1).
    for path in st.all_fields():
        leaf = path.rsplit(".", 1)[-1].removesuffix("[]")
        assert not CONTACT_WORDS & set(leaf.split("_")), path
        if leaf == "name":
            assert path in {"products[].name", "organizations[].name"}, path


# --- closed lists and taxonomies ------------------------------------------------


def _taxonomy_fields() -> list[tuple[str, list[str]]]:
    found = []
    for path, field in st.all_fields().items():
        keys = field.node.get("x-puente-taxonomy")
        if keys is not None:
            found.append((path, [keys] if isinstance(keys, str) else keys))
    return found


def _is_closed(path: str) -> bool:
    return st.enum_of(st.all_fields()[path].node) is not None


CLOSED = [(path, keys) for path, keys in _taxonomy_fields() if _is_closed(path)]


def test_taxonomy_annotations_name_existing_taxonomies() -> None:
    for _path, keys in _taxonomy_fields():
        for key in keys:
            assert st.taxonomy_terms(key)


def test_only_the_draft_code_lists_are_open() -> None:
    # Open lists are checked by the second pass instead of an enum (decision D2).
    open_lists = {path for path, _keys in _taxonomy_fields() if not _is_closed(path)}
    assert open_lists == {"harm_types", "rights", "x-puente-neuro.data_flows[].derived_features"}


@pytest.mark.parametrize(("path", "keys"), CLOSED, ids=[path for path, _ in CLOSED])
def test_closed_list_matches_its_taxonomy_in_order(path: str, keys: list[str]) -> None:
    enum = st.enum_of(st.all_fields()[path].node)
    assert enum == [term["code"] for key in keys for term in st.taxonomy_terms(key)]


def test_ai_involvement_uses_the_oecd_annex_c_links() -> None:
    enum = st.enum_of(st.all_fields()["ai_involvement"].node)
    assert enum == [*st.oecd_annex_c_codes(), "other"]


# --- second pass -------------------------------------------------------------------


def _eeg() -> dict[str, Any]:
    return copy.deepcopy(st.load_json(EXAMPLES / "valid" / "t3-consumer-eeg-headband.json"))


def _set(record: dict[str, Any], dotted: str, value: object) -> dict[str, Any]:
    target: Any = record
    *parents, last = dotted.split(".")
    for part in parents:
        target = target[int(part)] if part.isdigit() else target[part]
    if last.isdigit():
        target[int(last)] = value
    else:
        target[last] = value
    return record


SECOND_PASS = [
    ("rights.0", "cl.cpr.19.99", "/rights/0", "taxonomy"),
    (
        "x-puente-neuro.data_flows.0.derived_features.0",
        "thought_content",
        "/x-puente-neuro/data_flows/0/derived_features/0",
        "taxonomy",
    ),
    (
        "internal_only.right_of_reply.0.organization_ref",
        "nadie",
        "/internal_only/right_of_reply/0/organization_ref",
        "reference",
    ),
    (
        "x-puente-neuro.data_flows.0.product_ref",
        "otro",
        "/x-puente-neuro/data_flows/0/product_ref",
        "reference",
    ),
    (
        "x-puente-neuro.data_flows.0.third_party_recipients.0.organization_ref",
        "nadie",
        "/x-puente-neuro/data_flows/0/third_party_recipients/0/organization_ref",
        "reference",
    ),
    ("evidence_tier", "T4", "/tier_history", "reference"),
]


@pytest.mark.parametrize(("where", "value", "pointer", "keyword"), SECOND_PASS)
def test_second_pass_catches_what_the_schema_cannot(
    where: str, value: str, pointer: str, keyword: str
) -> None:
    record = _set(_eeg(), where, value)
    assert st.schema_problems(record) == []
    assert [(p.pointer, p.keyword) for p in st.problems(record)] == [(pointer, keyword)]


def test_second_pass_catches_duplicate_refs() -> None:
    record = _eeg()
    record["products"].append({"ref": "cintillo", "name": "Otro cintillo (ficticio)"})
    assert [(p.pointer, p.keyword) for p in st.problems(record)] == [
        ("/products/1/ref", "reference")
    ]


def test_second_pass_does_not_run_on_schema_invalid_records() -> None:
    record = _set(_eeg(), "rights.0", "cl.cpr.19.99")
    del record["country"]
    assert [p.keyword for p in st.problems(record)] == ["required"]
    assert [p.keyword for p in st.problems(["not", "an", "object"])] == ["type"]


# --- formats ---------------------------------------------------------------------


@pytest.mark.parametrize(
    ("fmt", "value", "ok"),
    [
        ("date-time", "2026-11-03T14:12:00-03:00", True),
        ("date-time", "2026-11-03T17:12:00Z", True),
        ("date-time", "2026-11-03T14:12:00", False),
        ("date-time", "2026-11-03 14:12:00-03:00", False),
        ("date-time", "ayer", False),
        ("date", "2026-11-03", True),
        ("date", "2026-11-3", False),
        ("date", "20261103", False),
        ("uuid", "0306553b-a3da-401d-8737-07ad5b59fd7a", True),
        ("uuid", "0306553B-A3DA-401D-8737-07AD5B59FD7A", False),
        ("uuid", "0306553ba3da401d873707ad5b59fd7a", False),
        ("uri", "https://example.org/a", True),
        ("uri", "example.org/a", False),
        ("uri", "https://example.org/a b", False),
        ("date-time", 7, True),  # type errors are the schema's job, not the format's
    ],
)
def test_format_checks_do_not_depend_on_optional_packages(
    fmt: str, value: object, ok: bool
) -> None:
    assert st.FORMATS.conforms(value, fmt) is ok


# --- CLI ---------------------------------------------------------------------------


def test_cli_reports_each_file(capsys: pytest.CaptureFixture[str]) -> None:
    good = str(VALID[0])
    bad = str(EXAMPLES / "invalid" / "unknown-tier.json")
    assert st.main(["validate", good]) == 0
    assert st.main(["validate", good, bad]) == 1
    out = capsys.readouterr().out
    assert f"{good}: ok" in out
    assert "/evidence_tier: enum:" in out


def test_cli_rejects_bad_usage(capsys: pytest.CaptureFixture[str]) -> None:
    assert st.main([]) == 2
    assert "Usage" in capsys.readouterr().err
