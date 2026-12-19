"""H3: no IP address or user agent is logged for intake and status routes.

The strongest test here starts a real uvicorn server, sends requests with a
forwarded client address and a distinctive User-Agent, and reads every log
record it produced. A control request to a public page shows that the same
setup does log the address there, so the private-route assertions cannot
pass just because logging was silent.
"""

from __future__ import annotations

import http.client
import logging
import threading
import time
from collections.abc import Iterator
from typing import Any

import pytest
import uvicorn
from fastapi import Request
from fastapi.testclient import TestClient

from puente.web.app import PuenteApp, create_app
from puente.web.privacy import AccessLogFilter, is_private_path, scrub_scope

FORWARDED_IP = "203.0.113.77"  # TEST-NET-3, never a real client
AGENT = "PuenteProbe/9.9 (fingerprint-canary)"
IDENTIFYING_HEADERS = {
    "User-Agent": AGENT,
    "X-Forwarded-For": FORWARDED_IP,
    "X-Real-IP": FORWARDED_IP,
    "Forwarded": f"for={FORWARDED_IP}",
    "Referer": "https://buscador.example/?q=mi+caso",
    "Sec-CH-UA": '"Chromium";v="140"',
    "Sec-CH-UA-Platform": '"Android"',
}


@pytest.mark.parametrize(
    "path",
    ["/reportar", "/reportar/", "/reportar/paso/3", "/estado/", "/REPORTAR/x", "/Estado"],
)
def test_private_paths_are_recognised(path: str) -> None:
    assert is_private_path(path)


@pytest.mark.parametrize("path", ["/", "/reportarios", "/estadisticas", "/revision/", "/static/x"])
def test_public_paths_are_not_private(path: str) -> None:
    assert not is_private_path(path)


def test_root_path_is_stripped_before_matching() -> None:
    assert is_private_path("/puente/reportar/", root_path="/puente")
    assert not is_private_path("/puente/", root_path="/puente")


@pytest.mark.hard_rule("H3")
def test_scrub_removes_address_and_fingerprint_but_keeps_what_forms_need() -> None:
    scope: dict[str, Any] = {
        "type": "http",
        "path": "/reportar/enviar",
        "client": ("198.51.100.4", 51000),
        "headers": [
            (b"user-agent", AGENT.encode()),
            (b"x-forwarded-for", FORWARDED_IP.encode()),
            (b"forwarded", b"for=203.0.113.77"),
            (b"referer", b"https://buscador.example/"),
            (b"sec-ch-ua", b'"Chromium"'),
            (b"sec-ch-ua-platform", b'"Android"'),
            (b"cf-connecting-ip", FORWARDED_IP.encode()),
            (b"cookie", b"csrf=abc"),
            (b"accept-language", b"es-CL"),
            (b"content-type", b"application/x-www-form-urlencoded"),
        ],
    }

    assert scrub_scope(scope) is True
    assert scope["client"] is None
    assert [name for name, _ in scope["headers"]] == [
        b"cookie",
        b"accept-language",
        b"content-type",
    ]


def test_scrub_leaves_public_routes_alone() -> None:
    scope: dict[str, Any] = {
        "type": "http",
        "path": "/",
        "client": ("198.51.100.4", 51000),
        "headers": [(b"user-agent", AGENT.encode())],
    }
    assert scrub_scope(scope) is False
    assert scope["client"] == ("198.51.100.4", 51000)


def test_scrub_ignores_lifespan_events() -> None:
    scope: dict[str, Any] = {"type": "lifespan"}
    assert scrub_scope(scope) is False
    assert scope == {"type": "lifespan"}


@pytest.mark.hard_rule("H3")
def test_handlers_on_private_routes_never_see_client_data(app: PuenteApp) -> None:
    async def probe(request: Request) -> dict[str, Any]:
        return {"client": request.client, "headers": sorted(request.headers.keys())}

    app.add_api_route("/reportar/_probe", probe)
    app.add_api_route("/_probe", probe)

    with TestClient(app) as client:
        private = client.get("/reportar/_probe", headers=IDENTIFYING_HEADERS).json()
        public = client.get("/_probe", headers=IDENTIFYING_HEADERS).json()

    assert private["client"] is None
    lowered = {name.lower() for name in IDENTIFYING_HEADERS}
    assert lowered.isdisjoint(private["headers"])
    # Control: the same request on a public route still carries the data.
    assert public["client"] is not None
    assert "user-agent" in public["headers"]


@pytest.mark.hard_rule("H3")
def test_access_log_filter_blanks_client_and_query_on_private_routes() -> None:
    record = logging.LogRecord(
        "uvicorn.access",
        logging.INFO,
        __file__,
        1,
        '%s - "%s %s HTTP/%s" %d',
        ("198.51.100.4:51000", "POST", "/estado/?codigo=salto-pino-rio", "1.1", 200),
        None,
    )
    assert AccessLogFilter().filter(record)
    message = record.getMessage()
    assert "198.51.100.4" not in message
    assert "codigo" not in message
    assert message == '- - "POST /estado/ HTTP/1.1" 200'


def test_access_log_filter_leaves_public_routes_alone() -> None:
    args = ("198.51.100.4:51000", "GET", "/?pagina=2", "1.1", 200)
    record = logging.LogRecord(
        "uvicorn.access", logging.INFO, __file__, 1, '%s - "%s %s HTTP/%s" %d', args, None
    )
    AccessLogFilter().filter(record)
    assert record.args == args


def test_filter_is_installed_once(settings: Any) -> None:
    create_app(settings)
    create_app(settings)
    filters = logging.getLogger("uvicorn.access").filters
    assert sum(isinstance(f, AccessLogFilter) for f in filters) == 1


@pytest.fixture
def live_server(app: PuenteApp) -> Iterator[int]:
    """Real uvicorn on a free port, trusting X-Forwarded-For as it would behind Caddy."""
    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=0,
        log_config=None,  # leave logging alone so caplog sees every record
        access_log=True,
        proxy_headers=True,
        forwarded_allow_ips="*",
        lifespan="off",
    )
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.monotonic() + 10
    while not server.started:
        if time.monotonic() > deadline:
            raise RuntimeError("uvicorn did not start")
        time.sleep(0.02)
    port: int = server.servers[0].sockets[0].getsockname()[1]
    try:
        yield port
    finally:
        server.should_exit = True
        thread.join(timeout=10)


def _get(port: int, path: str) -> int:
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        conn.request("GET", path, headers=IDENTIFYING_HEADERS)
        response = conn.getresponse()
        response.read()
        return response.status
    finally:
        conn.close()


@pytest.mark.hard_rule("H3")
def test_real_server_logs_nothing_identifying_on_private_routes(
    live_server: int, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)

    assert _get(live_server, "/reportar/?paso=1") == 200
    assert _get(live_server, "/estado/") == 200
    assert _get(live_server, "/reportar/no-existe") == 404
    private_log = "\n".join(r.getMessage() for r in caplog.records)

    caplog.clear()
    assert _get(live_server, "/") == 200
    public_log = "\n".join(r.getMessage() for r in caplog.records)

    # Control first: on a public page the forwarded address does reach the
    # log, so silence below is the scrub working, not logging being off.
    assert FORWARDED_IP in public_log

    assert "/reportar/" in private_log, "expected access lines for the private requests"
    for needle in (FORWARDED_IP, "127.0.0.1", AGENT, "fingerprint-canary", "buscador", "paso=1"):
        assert needle not in private_log
