"""Every visible string goes through gettext, and every catalog knows every string.

The pseudo-locale test renders each template with a translation function that
wraps strings in ⟦brackets⟧. Any visible text left outside brackets was
hard-coded in the template and would stay in Spanish in every other locale.
"""

from __future__ import annotations

import gettext
import re
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import pytest
from babel.messages.extract import extract_from_dir
from babel.messages.frontend import parse_mapping_cfg
from babel.messages.pofile import read_po
from fastapi.testclient import TestClient

from puente.config import Settings
from puente.web.app import create_app
from puente.web.i18n import SUPPORTED_LOCALES, catalog_path, load_translations
from puente.web.templating import build_environment

I18N_DIR = Path(__file__).resolve().parents[2] / "src" / "puente" / "web" / "i18n"
TEMPLATE_DIR = I18N_DIR.parent / "templates"

#: Proper nouns that read the same in every language.
UNTRANSLATED_LITERALS = ("Puente",)

#: Every template with every context that changes what it shows.
RENDERINGS: list[tuple[str, dict[str, Any]]] = [
    ("home.html", {"tested_rules": frozenset()}),
    ("home.html", {"tested_rules": frozenset({"H1", "H2"})}),
    ("closed.html", {"section": "intake"}),
    ("closed.html", {"section": "status"}),
    ("error.html", {"status_code": 400}),
    ("error.html", {"status_code": 404}),
    ("error.html", {"status_code": 405}),
    ("error.html", {"status_code": 500}),
]
PLACEHOLDER = re.compile(r"%\((\w+)\)s")


class Bracketing(gettext.NullTranslations):
    def gettext(self, message: str) -> str:
        return f"⟦{message}⟧"

    def ngettext(self, msgid1: str, msgid2: str, n: int) -> str:
        return f"⟦{msgid1 if n == 1 else msgid2}⟧"

    def pgettext(self, context: str, message: str) -> str:
        return f"⟦{message}⟧"

    def npgettext(self, context: str, msgid1: str, msgid2: str, n: int) -> str:
        return f"⟦{msgid1 if n == 1 else msgid2}⟧"


class VisibleText(HTMLParser):
    HUMAN_ATTRIBUTES = frozenset({"alt", "title", "placeholder", "aria-label", "aria-description"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.chunks: list[str] = []
        self._hidden = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style"}:
            self._hidden += 1
        self.chunks.extend(v for k, v in attrs if k in self.HUMAN_ATTRIBUTES and v)

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"}:
            self._hidden -= 1

    def handle_data(self, data: str) -> None:
        if not self._hidden and data.strip():
            self.chunks.append(data)


def untranslated_residue(chunk: str) -> str:
    residue = re.sub(r"⟦.*?⟧", "", chunk, flags=re.DOTALL)
    for literal in UNTRANSLATED_LITERALS:
        residue = residue.replace(literal, "")
    return re.sub(r"[\W\d_]", "", residue)


def source_message_ids(repo_root: Path) -> set[str]:
    with (repo_root / "scripts" / "babel.cfg").open(encoding="utf-8") as fh:
        method_map, options_map = parse_mapping_cfg(fh)  # type: ignore[no-untyped-call]
    ids: set[str] = set()
    for _file, _line, message, _comments, _context in extract_from_dir(
        str(repo_root), method_map, options_map
    ):
        ids.add(message[0] if isinstance(message, tuple) else message)
    return ids


def catalog_entries(locale: str) -> dict[str, str]:
    with (I18N_DIR / catalog_path(locale)).open("rb") as fh:  # type: ignore[arg-type]
        catalog = read_po(fh)
    return {m.id: m.string for m in catalog if m.id and isinstance(m.id, str)}  # type: ignore[misc]


def test_every_template_is_covered_by_the_pseudo_locale_test() -> None:
    pages = {p.name for p in TEMPLATE_DIR.glob("*.html") if p.name != "base.html"}
    assert pages == {name for name, _ in RENDERINGS}


@pytest.mark.parametrize(("template", "context"), RENDERINGS)
def test_all_visible_text_is_translatable(template: str, context: dict[str, Any]) -> None:
    env = build_environment(Bracketing(), "es-CL")
    parser = VisibleText()
    parser.feed(env.get_template(template).render(**context))

    assert parser.chunks
    hard_coded = [c.strip() for c in parser.chunks if untranslated_residue(c)]
    assert hard_coded == []


@pytest.mark.parametrize("locale", SUPPORTED_LOCALES)
def test_catalogs_contain_exactly_the_source_strings(repo_root: Path, locale: str) -> None:
    source = source_message_ids(repo_root)
    catalog = set(catalog_entries(locale))
    hint = "run: uv run python scripts/i18n_update.py"
    assert source - catalog == set(), f"missing from {locale}; {hint}"
    assert catalog - source == set(), f"obsolete in {locale}; {hint}"


def test_english_catalog_is_complete_and_keeps_placeholders() -> None:
    for msgid, msgstr in catalog_entries("en").items():
        assert msgstr, f"untranslated: {msgid!r}"
        assert sorted(PLACEHOLDER.findall(msgid)) == sorted(PLACEHOLDER.findall(msgstr)), msgid


def test_untranslated_locales_fall_back_to_spanish() -> None:
    assert load_translations("pt_BR").gettext("Volver al inicio") == "Volver al inicio"
    assert load_translations("es_CL").gettext("Volver al inicio") == "Volver al inicio"
    assert load_translations("en").gettext("Volver al inicio") == "Back to the start page"


def test_unknown_locale_is_rejected() -> None:
    with pytest.raises(ValueError, match="unsupported locale"):
        load_translations("fr")


def test_english_deployment_serves_english() -> None:
    settings = Settings(env="test", default_locale="en", _env_file=None)
    with TestClient(create_app(settings)) as client:
        html = client.get("/").text
    assert '<html lang="en">' in html
    assert "Tell us what happened to you with a technology" in html
