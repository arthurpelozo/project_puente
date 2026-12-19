"""Jinja2 environments, one per locale, with gettext installed.

``StrictUndefined`` turns a typo in a template variable into an error during
tests instead of an empty gap on a page someone is reading in a hurry.
"""

from __future__ import annotations

import gettext
from functools import cache

from jinja2 import Environment, PackageLoader, StrictUndefined, select_autoescape
from starlette.templating import Jinja2Templates

from puente.web.i18n import HTML_LANG, Locale, load_translations

STATIC_PREFIX = "/static/"


def static_url(path: str) -> str:
    """Same-origin URL for a file under ``web/static``. Never an absolute URL (H2)."""
    return STATIC_PREFIX + path.lstrip("/")


def build_environment(translations: gettext.NullTranslations, html_lang: str) -> Environment:
    env = Environment(
        loader=PackageLoader("puente.web", "templates"),
        autoescape=select_autoescape(["html"]),
        undefined=StrictUndefined,
        extensions=["jinja2.ext.i18n"],
        trim_blocks=True,
        lstrip_blocks=True,
    )
    # newstyle gettext autoescapes translated strings and supports %(name)s
    # placeholders, so a translator cannot inject markup by accident.
    env.install_gettext_translations(translations, newstyle=True)  # type: ignore[attr-defined]
    env.globals["static"] = static_url
    env.globals["html_lang"] = html_lang
    return env


@cache
def templates_for(locale: Locale) -> Jinja2Templates:
    env = build_environment(load_translations(locale), HTML_LANG[locale])
    return Jinja2Templates(env=env)
