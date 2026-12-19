"""Vendored files match their recorded provenance, and templates reference real files."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

STATIC = Path(__file__).resolve().parents[2] / "src" / "puente" / "web" / "static"
TEMPLATES = STATIC.parent / "templates"


def test_vendored_files_match_their_recorded_hashes() -> None:
    manifest = json.loads((STATIC / "vendor" / "vendor.json").read_text(encoding="utf-8"))
    assert manifest
    for filename, record in manifest.items():
        data = (STATIC / "vendor" / filename).read_bytes()
        assert hashlib.sha256(data).hexdigest() == record["sha256"], filename
        assert (STATIC / "vendor" / record["licence_file"]).is_file()


def test_every_vendored_file_is_recorded() -> None:
    manifest = json.loads((STATIC / "vendor" / "vendor.json").read_text(encoding="utf-8"))
    licence_files = {record["licence_file"] for record in manifest.values()}
    on_disk = {p.name for p in (STATIC / "vendor").iterdir()} - {"vendor.json"} - licence_files
    assert on_disk == set(manifest)


def test_static_references_in_templates_exist() -> None:
    pattern = re.compile(r"static\('([^']+)'\)")
    references = {
        ref
        for template in TEMPLATES.glob("*.html")
        for ref in pattern.findall(template.read_text())
    }
    assert references
    missing = sorted(ref for ref in references if not (STATIC / ref).is_file())
    assert missing == []
