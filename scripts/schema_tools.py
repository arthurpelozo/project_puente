"""Load and check Puente Incident Records against the schema and the taxonomies.

Usage: uv run python scripts/schema_tools.py validate RECORD.json [...]

A record is checked in two passes. The JSON Schema pass covers shape, types and
closed lists. The second pass covers what JSON Schema cannot express here:
draft code lists that are deliberately not enums (harm types, rights, derived
features; decision D2) and references between parts of one record, such as an
organization pointing at a product. Partners who validate records with another
JSON Schema tool get the first pass and should know they are missing the second.

The tests, the docs generator and this CLI share these functions, which is why
they live in one module under scripts/ instead of the runtime package: nothing
in the web service validates records yet. Phase 5 exports will.
"""

from __future__ import annotations

import json
import re
import sys
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from datetime import date, datetime
from functools import cache
from pathlib import Path
from typing import Any, cast
from uuid import UUID

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schema"
TAXONOMY_DIR = ROOT / "taxonomy"
CORE_SCHEMA = SCHEMA_DIR / "puente-incident.v0.1.schema.json"
NEURO_SCHEMA = SCHEMA_DIR / "puente-neuro-extension.v0.1.schema.json"
TAXONOMY_SCHEMA = TAXONOMY_DIR / "taxonomy.schema.json"

JSON = dict[str, Any]


@dataclass(frozen=True, order=True)
class Problem:
    """One reason a record is invalid. ``keyword`` is the JSON Schema keyword
    that failed, or ``taxonomy`` / ``reference`` for the second pass."""

    pointer: str
    keyword: str
    message: str


# --- loading ---------------------------------------------------------------


def load_json(path: Path) -> JSON:
    return cast(JSON, json.loads(path.read_text(encoding="utf-8")))


def load_yaml(path: Path) -> JSON:
    return cast(JSON, yaml.safe_load(path.read_text(encoding="utf-8")))


@cache
def core_schema() -> JSON:
    return load_json(CORE_SCHEMA)


@cache
def neuro_schema() -> JSON:
    return load_json(NEURO_SCHEMA)


@cache
def taxonomies() -> dict[str, JSON]:
    """Every taxonomy file, keyed by its ``taxonomy`` name."""
    loaded = {}
    for path in sorted(TAXONOMY_DIR.glob("*.yaml")):
        data = load_yaml(path)
        loaded[data["taxonomy"]] = data
    return loaded


def taxonomy_terms(key: str) -> list[JSON]:
    """Terms of a taxonomy, or of one layer when ``key`` is ``name/Ln``."""
    name, _, layer = key.partition("/")
    data = taxonomies()[name]
    if not layer:
        return cast(list[JSON], data["terms"])
    for entry in data["layers"]:
        if entry["id"] == layer:
            return cast(list[JSON], entry["terms"])
    raise KeyError(key)


def taxonomy_codes(keys: str | Iterable[str]) -> set[str]:
    if isinstance(keys, str):
        keys = [keys]
    return {term["code"] for key in keys for term in taxonomy_terms(key)}


# --- format checks -----------------------------------------------------------
#
# jsonschema checks "date-time" and "uri" only when optional packages are
# installed, and passes silently otherwise. These checkers use the standard
# library so that the formats are always enforced.

FORMATS = FormatChecker(formats=())


@FORMATS.checks("date-time", raises=ValueError)
def _is_datetime(value: object) -> bool:
    if not isinstance(value, str):
        return True
    if "T" not in value:
        raise ValueError("date and time must be separated by 'T'")
    if datetime.fromisoformat(value).tzinfo is None:
        raise ValueError("timestamp needs a UTC offset")
    return True


@FORMATS.checks("date", raises=ValueError)
def _is_date(value: object) -> bool:
    if isinstance(value, str):
        date.fromisoformat(value)
        if len(value) != 10:
            raise ValueError("date must be YYYY-MM-DD")
    return True


@FORMATS.checks("uuid", raises=ValueError)
def _is_uuid(value: object) -> bool:
    if isinstance(value, str) and str(UUID(value)) != value:
        raise ValueError("UUID must be lowercase with hyphens")
    return True


@FORMATS.checks("uri")
def _is_uri(value: object) -> bool:
    if not isinstance(value, str):
        return True
    scheme, sep, rest = value.partition("://")
    return bool(sep) and scheme.isalpha() and bool(rest) and " " not in value


# --- validation --------------------------------------------------------------


@cache
def record_validator() -> Draft202012Validator:
    registry: Registry[Any] = Registry().with_resources(
        (schema["$id"], Resource.from_contents(schema))
        for schema in (core_schema(), neuro_schema())
    )
    return Draft202012Validator(core_schema(), registry=registry, format_checker=FORMATS)


@cache
def taxonomy_validator() -> Draft202012Validator:
    return Draft202012Validator(load_json(TAXONOMY_SCHEMA), format_checker=FORMATS)


def _pointer(parts: Iterable[object]) -> str:
    return "".join(f"/{part}" for part in parts)


def schema_problems(record: object) -> list[Problem]:
    return sorted(
        Problem(_pointer(error.absolute_path), str(error.validator), error.message)
        for error in record_validator().iter_errors(record)
    )


def _codes(record: JSON, field: str, allowed: set[str], base: str = "") -> Iterator[Problem]:
    for index, code in enumerate(record.get(field, [])):
        if code not in allowed:
            yield Problem(f"{base}/{field}/{index}", "taxonomy", f"{code!r} is not a known code")


def _refs(items: Iterable[object], allowed: set[str], pointer: str, what: str) -> Iterator[Problem]:
    for index, ref in enumerate(items):
        if ref not in allowed:
            yield Problem(f"{pointer}/{index}", "reference", f"no {what} with ref {ref!r}")


def semantic_problems(record: JSON) -> list[Problem]:
    """Second pass. Assumes the record already passed the schema."""
    problems: list[Problem] = []
    problems += _codes(record, "harm_types", taxonomy_codes("harm_types"))
    problems += _codes(record, "rights", taxonomy_codes(["rights_cl", "rights_iachr"]))

    products = [item["ref"] for item in record.get("products", [])]
    organizations = [item["ref"] for item in record.get("organizations", [])]
    for field, refs in (("products", products), ("organizations", organizations)):
        seen: set[str] = set()
        for index, ref in enumerate(refs):
            if ref in seen:
                problems.append(Problem(f"/{field}/{index}/ref", "reference", "duplicate ref"))
            seen.add(ref)

    for index, org in enumerate(record.get("organizations", [])):
        pointer = f"/organizations/{index}/products"
        problems += _refs(org.get("products", []), set(products), pointer, "product")
    for index, reply in enumerate(record.get("internal_only", {}).get("right_of_reply", [])):
        if reply["organization_ref"] not in organizations:
            pointer = f"/internal_only/right_of_reply/{index}/organization_ref"
            message = f"no organization with ref {reply['organization_ref']!r}"
            problems.append(Problem(pointer, "reference", message))

    features = taxonomy_codes("neuro_layers/L2")
    flows = record.get("x-puente-neuro", {}).get("data_flows", [])
    for index, flow in enumerate(flows):
        base = f"/x-puente-neuro/data_flows/{index}"
        problems += _codes(flow, "derived_features", features, base)
        if "product_ref" in flow and flow["product_ref"] not in products:
            problems.append(
                Problem(f"{base}/product_ref", "reference", f"no product {flow['product_ref']!r}")
            )
        for r_index, recipient in enumerate(flow.get("third_party_recipients", [])):
            ref = recipient.get("organization_ref")
            if ref is not None and ref not in organizations:
                pointer = f"{base}/third_party_recipients/{r_index}/organization_ref"
                problems.append(Problem(pointer, "reference", f"no organization {ref!r}"))

    history = record.get("tier_history", [])
    if history and history[-1]["to"] != record["evidence_tier"]:
        problems.append(
            Problem("/tier_history", "reference", "last tier change does not match evidence_tier")
        )
    return sorted(problems)


def problems(record: object) -> list[Problem]:
    """All problems: schema first; the second pass runs only on schema-valid records."""
    found = schema_problems(record)
    if found or not isinstance(record, Mapping):
        return found
    return semantic_problems(dict(record))


# --- schema walking (used by the docs generator and the tests) ----------------


@dataclass(frozen=True)
class Field:
    path: str
    node: JSON
    required: bool


def resolve(node: JSON, root: JSON) -> JSON:
    """Follow local ``#/$defs/...`` references; keep the node's own keywords."""
    ref = node.get("$ref")
    if not isinstance(ref, str) or not ref.startswith("#/"):
        return node
    target: Any = root
    for part in ref[2:].split("/"):
        target = target[part]
    merged = {**resolve(cast(JSON, target), root), **node}
    merged.pop("$ref")
    return merged


def walk(schema: JSON, prefix: str = "") -> Iterator[Field]:
    """Every property in the schema, depth first, with dotted paths and ``[]``
    for array items: ``organizations[].roles``."""
    yield from _walk(schema, schema, prefix)


def _walk(node: JSON, root: JSON, prefix: str) -> Iterator[Field]:
    node = resolve(node, root)
    required = set(node.get("required", []))
    for name, child in node.get("properties", {}).items():
        path = f"{prefix}{name}"
        resolved = resolve(child, root)
        yield Field(path, resolved, name in required)
        if resolved.get("type") == "object":
            yield from _walk(resolved, root, f"{path}.")
        items = resolved.get("items")
        if resolved.get("type") == "array" and isinstance(items, dict):
            items = resolve(items, root)
            if items.get("type") == "object":
                yield from _walk(items, root, f"{path}[].")


def all_fields() -> dict[str, Field]:
    """Core fields plus the extension's, the latter under ``x-puente-neuro.``."""
    fields = {f.path: f for f in walk(core_schema())}
    fields.update({f.path: f for f in walk(neuro_schema(), "x-puente-neuro.")})
    return fields


def enum_of(node: JSON) -> list[str] | None:
    """The closed list of values a field (or its items) takes, if any."""
    if "enum" in node:
        return cast(list[str], node["enum"])
    items = node.get("items")
    if isinstance(items, dict) and "enum" in items:
        return cast(list[str], items["enum"])
    return None


# --- OECD transcription and mapping --------------------------------------------

OECD_DOC = ROOT / "docs" / "standards" / "oecd-crf-criteria.md"
OECD_MAPPING = ROOT / "mappings" / "oecd_crf.yaml"

_CITATION = re.compile(r"\s*\((?:[A-Za-z]+\[\d+\](?:; [A-Za-z]+\[\d+\])*|OECD|Annex C)\)\.?\s*$")


def markdown_table(text: str, first_header: str) -> list[list[str]]:
    """Body rows of the first table whose header row starts with ``first_header``."""
    rows: list[list[str]] = []
    inside = False
    for line in text.splitlines():
        if not line.startswith("|"):
            if inside:
                break
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not inside:
            inside = cells[0] == first_header
        elif not set(cells[0]) <= {"-", ":"}:
            rows.append(cells)
    return rows


@dataclass(frozen=True)
class Criterion:
    number: int
    dimension: str
    name: str
    answer_format: str
    sub_criteria: str
    mandatory: bool
    recurrent: bool
    pages: str

    def values(self) -> list[str]:
        """The sub-criteria as a list, without the trailing citation marker."""
        text = _CITATION.sub("", self.sub_criteria).rstrip(".")
        return [part.strip() for part in text.split(";")]


def oecd_criteria() -> list[Criterion]:
    text = OECD_DOC.read_text(encoding="utf-8")
    return [
        Criterion(int(n), dim, name, fmt, sub, mand == "yes", rec == "yes", pages)
        for n, dim, name, fmt, sub, mand, rec, pages in markdown_table(text, "#")
    ]


def oecd_annex_c_codes() -> list[str]:
    rows = markdown_table(OECD_DOC.read_text(encoding="utf-8"), "Category")
    return [row[2].strip("`") for row in rows]


# --- CLI -----------------------------------------------------------------------


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] != "validate":
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 2
    failed = False
    for name in argv[1:]:
        found = problems(load_json(Path(name)))
        failed = failed or bool(found)
        for problem in found:
            print(f"{name}: {problem.pointer or '/'}: {problem.keyword}: {problem.message}")
        if not found:
            print(f"{name}: ok")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
