"""schema/README.md is generated and must match the schema it describes."""

from __future__ import annotations

from pathlib import Path

import pytest

import generate_schema_docs as docs
import schema_tools as st


def test_committed_docs_are_up_to_date() -> None:
    assert docs.main(["--check"]) == 0


def test_docs_list_every_field_and_every_code_list() -> None:
    text = docs.render()
    for path in st.all_fields():
        assert f"| `{path}` |" in text, path
    for key in docs.referenced_taxonomies():
        assert f'<a id="{docs.anchor(key)}"></a>' in text
        for term in st.taxonomy_terms(key):
            assert f"| `{term['code']}` |" in text


def test_docs_flag_unverified_legal_codes() -> None:
    text = docs.render()
    for code in sorted(st.taxonomy_codes(["rights_cl", "rights_iachr"])):
        row = next(line for line in text.splitlines() if line.startswith(f"| `{code}` |"))
        assert row.endswith("| no, TODO(VERIFY) |"), row


def test_table_cells_escape_pipes() -> None:
    assert docs.cell("a|b\n c") == "a\\|b c"


def test_check_detects_stale_docs(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    target = tmp_path / "README.md"
    target.write_text("old\n", encoding="utf-8")
    monkeypatch.setattr(docs, "OUTPUT", target)
    assert docs.main(["--check"]) == 1
    assert docs.main([]) == 0
    assert target.read_text(encoding="utf-8") == docs.render()
    assert docs.main(["--check"]) == 0
    assert docs.main(["--bogus"]) == 2
