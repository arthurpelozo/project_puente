"""Translation catalogs for the user interface.

Message ids are written in Chilean Spanish (ADR-0001). A missing or partial
catalog therefore falls back to Spanish, the language of the people Puente
serves, and never to English.

Catalogs are read from the ``.po`` files at startup and compiled in memory,
so the source tree holds no build artefacts and a translator's edit shows up
on the next restart without a compile step.
"""

from __future__ import annotations

import gettext
from functools import lru_cache
from importlib.resources import files
from io import BytesIO
from typing import Final, Literal

from babel.messages.mofile import write_mo
from babel.messages.pofile import read_po
from babel.support import Translations

Locale = Literal["es_CL", "pt_BR", "en"]

SOURCE_LOCALE: Final[Locale] = "es_CL"
SUPPORTED_LOCALES: Final[tuple[Locale, ...]] = ("es_CL", "pt_BR", "en")
DOMAIN: Final = "messages"

#: Value for ``<html lang>``. BCP 47 uses a hyphen where gettext uses "_".
HTML_LANG: Final[dict[Locale, str]] = {"es_CL": "es-CL", "pt_BR": "pt-BR", "en": "en"}


def catalog_path(locale: Locale) -> str:
    return f"{locale}/LC_MESSAGES/{DOMAIN}.po"


@lru_cache(maxsize=len(SUPPORTED_LOCALES))
def load_translations(locale: Locale) -> gettext.NullTranslations:
    if locale not in SUPPORTED_LOCALES:
        raise ValueError(f"unsupported locale: {locale!r}")
    po_file = files(__package__).joinpath(catalog_path(locale))
    if not po_file.is_file():
        return gettext.NullTranslations()
    with po_file.open("rb") as fh:
        catalog = read_po(fh, locale=locale, domain=DOMAIN)
    buffer = BytesIO()
    write_mo(buffer, catalog)
    buffer.seek(0)
    return Translations(buffer, domain=DOMAIN)
