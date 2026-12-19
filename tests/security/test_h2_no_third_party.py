"""H2: report content is never sent to a third-party service.

The browser is the leak most likely to happen by accident: one font or script
tag pointing at a CDN tells that CDN who opened the reporting page and when.
These tests check the policy header, the rendered HTML, and the source tree.
"""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from types import ModuleType

import pytest
from fastapi import Response
from fastapi.testclient import TestClient

from puente.web.app import PuenteApp

HTML_PAGES = ["/", "/reportar/", "/estado/", "/pagina-que-no-existe"]
ALL_RESPONSES = [
    *HTML_PAGES,
    "/healthz",
    "/static/css/puente.css",
    "/static/img/puente.svg",
    "/static/vendor/htmx-2.0.11.min.js",
    "/static/no-existe.css",
]

#: (tag, attribute) pairs through which a page makes the browser fetch something.
RESOURCE_ATTRIBUTES = {
    ("audio", "src"),
    ("button", "formaction"),
    ("embed", "src"),
    ("form", "action"),
    ("iframe", "src"),
    ("img", "src"),
    ("img", "srcset"),
    ("input", "formaction"),
    ("link", "href"),
    ("object", "data"),
    ("script", "src"),
    ("source", "src"),
    ("source", "srcset"),
    ("track", "src"),
    ("video", "poster"),
    ("video", "src"),
}


class PageScanner(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.resources: list[tuple[str, str, str]] = []
        self.problems: list[str] = []
        self._in_script_without_src = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {name: value or "" for name, value in attrs}
        for name, value in attributes.items():
            if (tag, name) in RESOURCE_ATTRIBUTES:
                self.resources.append((tag, name, value))
            if name.startswith("on"):
                self.problems.append(f"<{tag} {name}=...> inline event handler")
            if name == "style":
                self.problems.append(f"<{tag} style=...> inline style")
            if value.strip().lower().startswith("javascript:"):
                self.problems.append(f"<{tag} {name}> javascript: URL")
        if tag == "style":
            self.problems.append("<style> element")
        if tag == "meta" and attributes.get("http-equiv", "").lower() == "refresh":
            self.problems.append("<meta http-equiv=refresh>")
        if tag == "script" and "src" not in attributes:
            self._in_script_without_src = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "script":
            self._in_script_without_src = False

    def handle_data(self, data: str) -> None:
        if self._in_script_without_src and data.strip():
            self.problems.append("inline <script> content")


def is_same_origin(url: str) -> bool:
    """A path on this host. ``/\\host`` counts as external: browsers read it as ``//host``."""
    candidates = [part.strip().split(" ")[0] for part in url.split(",") if part.strip()]
    return bool(candidates) and all(
        c.startswith("/") and not c.startswith(("//", "/\\")) for c in candidates
    )


def scan(html: str) -> PageScanner:
    scanner = PageScanner()
    scanner.feed(html)
    scanner.close()
    return scanner


def csp_directives(header: str) -> dict[str, list[str]]:
    directives: dict[str, list[str]] = {}
    for part in header.split(";"):
        tokens = part.split()
        if tokens:
            directives[tokens[0]] = tokens[1:]
    return directives


@pytest.mark.hard_rule("H2")
@pytest.mark.parametrize("path", ALL_RESPONSES)
def test_every_response_carries_a_self_only_csp(client: TestClient, path: str) -> None:
    response = client.get(path)
    directives = csp_directives(response.headers["content-security-policy"])

    assert directives["default-src"] == ["'self'"]
    assert directives["object-src"] == ["'none'"]
    assert directives["frame-ancestors"] == ["'none'"]
    assert directives["form-action"] == ["'self'"]
    for values in directives.values():
        assert "'unsafe-inline'" not in values
        assert "'unsafe-eval'" not in values
        assert "*" not in values


@pytest.mark.hard_rule("H2")
def test_a_route_cannot_loosen_the_policy(app: PuenteApp) -> None:
    def permissive() -> Response:
        return Response("x", headers={"Content-Security-Policy": "default-src *"})

    app.add_api_route("/permissive", permissive)
    with TestClient(app) as client:
        csp = client.get("/permissive").headers.get_list("content-security-policy")

    assert len(csp) == 1
    assert csp_directives(csp[0])["default-src"] == ["'self'"]


@pytest.mark.hard_rule("H2")
@pytest.mark.parametrize("path", HTML_PAGES)
def test_pages_fetch_only_same_origin_resources(client: TestClient, path: str) -> None:
    scanner = scan(client.get(path).text)

    assert scanner.resources, "scanner found no resources; the test would pass vacuously"
    external = [r for r in scanner.resources if not is_same_origin(r[2])]
    assert external == []


@pytest.mark.hard_rule("H2")
@pytest.mark.parametrize("path", HTML_PAGES)
def test_pages_contain_no_inline_code_or_styles(client: TestClient, path: str) -> None:
    assert scan(client.get(path).text).problems == []


@pytest.mark.hard_rule("H2")
@pytest.mark.parametrize("path", ["/docs", "/redoc", "/openapi.json", "/docs/oauth2-redirect"])
def test_cdn_backed_api_docs_are_disabled(client: TestClient, path: str) -> None:
    # FastAPI's default /docs and /redoc pages load Swagger UI and ReDoc from
    # cdn.jsdelivr.net. The URL is inside the framework, so no grep finds it.
    assert client.get(path).status_code == 404


@pytest.mark.hard_rule("H2")
def test_shipped_code_has_no_third_party_references(
    third_party_checker: ModuleType, repo_root: Path
) -> None:
    violations = third_party_checker.scan(repo_root)
    assert [v.render(repo_root) for v in violations] == []


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("/static/css/puente.css", True),
        ("/", True),
        ("/a.png 1x, /b.png 2x", True),
        ("https://cdn.example.org/x.js", False),
        ("//cdn.example.org/x.js", False),
        ("http://example.org/", False),
        ("data:image/png;base64,AAAA", False),
        ("javascript:alert(1)", False),
        ("/\\cdn.example.org/x.js", False),
        ("/a.png 1x, https://cdn.example.org/b.png 2x", False),
    ],
)
def test_same_origin_classifier(url: str, expected: bool) -> None:
    assert is_same_origin(url) is expected
