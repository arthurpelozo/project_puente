"""The H2 gate in CI catches what it claims to catch."""

from __future__ import annotations

from pathlib import Path
from types import ModuleType

import pytest


def _write(root: Path, relative: str, text: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.mark.hard_rule("H2")
def test_planted_violations_are_all_reported(
    tmp_path: Path, third_party_checker: ModuleType
) -> None:
    _write(
        tmp_path,
        "src/puente/web/templates/page.html",
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter">\n'
        '<script src="//cdn.example.org/lib.js"></script>\n'
        '<svg xmlns="http://www.w3.org/2000/svg"></svg>\n',
    )
    _write(
        tmp_path,
        "src/puente/web/static/css/site.css",
        "body { background: url(https://img.example.net/a.png); }\n",
    )
    _write(
        tmp_path,
        "src/puente/intake/leak.py",
        "import requests\n"
        "from urllib import request\n"
        "from http.client import HTTPSConnection\n"
        "import sentry_sdk\n",
    )
    _write(
        tmp_path, "src/puente/intake/fine.py", "from fastapi import Request\nimport sqlalchemy\n"
    )
    _write(tmp_path, "deploy/Caddyfile", "import https://api.openai.com/v1\n")

    found = sorted(v.render(tmp_path) for v in third_party_checker.scan(tmp_path))

    leak, css, page = (
        "src/puente/intake/leak.py",
        "src/puente/web/static/css/site.css",
        "src/puente/web/templates/page.html",
    )
    assert found == [
        "deploy/Caddyfile:1: third-party domain 'api.openai.com'",
        f"{leak}:1: outbound network client import 'requests'",
        f"{leak}:2: outbound network client import 'urllib.request'",
        f"{leak}:3: outbound network client import 'http.client'",
        f"{leak}:4: outbound network client import 'sentry_sdk'",
        f"{css}:1: external URL 'https://img.example.net' in a web asset",
        f"{page}:1: external URL 'https://fonts.googleapis.com' in a web asset",
        f"{page}:1: third-party domain 'fonts.googleapis.com'",
        f"{page}:2: external URL '//cdn.example.org' in a web asset",
    ]


def test_clean_tree_passes(tmp_path: Path, third_party_checker: ModuleType) -> None:
    _write(tmp_path, "src/puente/web/templates/page.html", '<link href="/static/css/puente.css">\n')
    assert third_party_checker.main([str(tmp_path)]) == 0


def test_every_deployment_file_it_scans_exists(third_party_checker: ModuleType) -> None:
    # A moved or renamed file would drop out of the scan without any error.
    root = Path(__file__).resolve().parents[2]
    missing = [name for name in third_party_checker.DEPLOYMENT_FILES if not (root / name).is_file()]
    assert missing == []
