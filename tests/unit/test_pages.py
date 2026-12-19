"""Public pages: the Spanish home page, closed intake, error pages, headers."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from puente.web.app import PuenteApp
from puente.web.promises import ALL_RULES, TESTED_RULES

TESTS_DIR = Path(__file__).resolve().parents[1]
MARKER = re.compile(r"hard_rule\(([^)]*)\)")


def test_home_is_spanish_and_says_it_is_a_prototype(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert '<html lang="es-CL">' in response.text
    assert "Esto es un prototipo." in response.text
    assert "Todos los casos son ficticios" in response.text


def rules_with_tests() -> set[str]:
    found: set[str] = set()
    for path in TESTS_DIR.rglob("test_*.py"):
        for args in MARKER.findall(path.read_text(encoding="utf-8")):
            found.update(re.findall(r"H[1-8]", args))
    return found


def test_home_claims_a_promise_is_tested_only_when_a_test_exists() -> None:
    # The page tells reporters which promises are enforced today. It must not
    # run ahead of the test suite, and it should not lag behind it either.
    assert rules_with_tests() == set(TESTED_RULES)


def test_home_lists_every_promise_with_its_state(client: TestClient) -> None:
    html = client.get("/").text
    for rule in ALL_RULES:
        state = "is-tested" if rule in TESTED_RULES else "is-pending"
        assert f'id="promesa-{rule.lower()}" class="{state}"' in html


@pytest.mark.parametrize("path", ["/reportar/", "/estado/"])
def test_intake_and_status_say_they_are_not_open(client: TestClient, path: str) -> None:
    response = client.get(path)
    assert response.status_code == 200
    assert "Todavía no puedes" in response.text
    assert response.headers["cache-control"] == "no-store"


def test_public_pages_may_be_cached(client: TestClient) -> None:
    assert "cache-control" not in client.get("/").headers


def test_not_found_page_is_html_in_spanish(client: TestClient) -> None:
    response = client.get("/no-existe")
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("text/html")
    assert "No encontramos esta página" in response.text


def test_method_not_allowed_page(client: TestClient) -> None:
    response = client.post("/")
    assert response.status_code == 405
    assert "Esta acción no está permitida aquí" in response.text


def test_server_error_page_does_not_leak_the_exception(app: PuenteApp) -> None:
    def explode() -> None:
        raise RuntimeError("detalle-interno-que-no-debe-verse")

    app.add_api_route("/explota", explode)
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/explota")

    assert response.status_code == 500
    assert "Algo falló de nuestro lado" in response.text
    assert "detalle-interno" not in response.text


def test_missing_static_file_gets_a_bare_404(client: TestClient) -> None:
    response = client.get("/static/no-existe.js")
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("text/plain")


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.text == "ok"


@pytest.mark.parametrize(
    ("header", "value"),
    [
        ("referrer-policy", "no-referrer"),
        ("x-content-type-options", "nosniff"),
        ("x-frame-options", "DENY"),
        ("cross-origin-opener-policy", "same-origin"),
        ("cross-origin-resource-policy", "same-origin"),
    ],
)
def test_hardening_headers(client: TestClient, header: str, value: str) -> None:
    assert client.get("/").headers[header] == value


def test_permissions_policy_disables_sensors(client: TestClient) -> None:
    policy = client.get("/").headers["permissions-policy"]
    for feature in ("camera", "microphone", "geolocation", "browsing-topics"):
        assert f"{feature}=()" in policy
