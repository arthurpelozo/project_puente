"""Response headers that keep every page self-contained (rule H2).

The Content Security Policy only allows resources from Puente's own origin,
so a template that pulls a font, script or image from a CDN breaks in the
browser, where a developer sees it, instead of sending the visitor's address
to a third party without anyone noticing.

No ``unsafe-inline`` and no ``unsafe-eval``: templates may not contain inline
scripts, inline styles or event handler attributes (tests enforce this).
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Final

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from puente.web.privacy import is_private_path

CONTENT_SECURITY_POLICY: Final = "; ".join(
    [
        "default-src 'self'",
        "base-uri 'none'",
        "form-action 'self'",
        "frame-ancestors 'none'",
        "object-src 'none'",
    ]
)

#: Browser features the reporting flow never needs. ``camera`` is off even
#: though evidence photos are planned: a file input opens the phone's own
#: camera app without page-level camera access.
PERMISSIONS_POLICY: Final = ", ".join(
    f"{feature}=()"
    for feature in (
        "accelerometer",
        "browsing-topics",
        "camera",
        "display-capture",
        "geolocation",
        "gyroscope",
        "magnetometer",
        "microphone",
        "payment",
        "usb",
    )
)

BASE_HEADERS: Final[tuple[tuple[bytes, bytes], ...]] = (
    (b"content-security-policy", CONTENT_SECURITY_POLICY.encode()),
    (b"permissions-policy", PERMISSIONS_POLICY.encode()),
    (b"referrer-policy", b"no-referrer"),
    (b"x-content-type-options", b"nosniff"),
    (b"x-frame-options", b"DENY"),
    (b"cross-origin-opener-policy", b"same-origin"),
    (b"cross-origin-resource-policy", b"same-origin"),
)

#: Pages that show report content or staff data. ``no-store`` keeps them out
#: of the browser cache and the back/forward cache, which matters on shared
#: or borrowed phones.
NO_STORE_PREFIXES: Final = ("/revision",)


def _needs_no_store(path: str) -> bool:
    if is_private_path(path):
        return True
    return any(path == p or path.startswith(p + "/") for p in NO_STORE_PREFIXES)


def _merge(
    existing: Iterable[tuple[bytes, bytes]], extra: Iterable[tuple[bytes, bytes]]
) -> list[tuple[bytes, bytes]]:
    """Our values win: a route cannot loosen the policy by setting its own header."""
    extra = list(extra)
    names = {name for name, _ in extra}
    return [(k, v) for k, v in existing if k.lower() not in names] + extra


class SecurityHeadersMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        extra = list(BASE_HEADERS)
        if _needs_no_store(scope.get("path", "")):
            extra.append((b"cache-control", b"no-store"))

        async def send_with_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                message["headers"] = _merge(message.get("headers", []), extra)
            await send(message)

        await self.app(scope, receive, send_with_headers)
