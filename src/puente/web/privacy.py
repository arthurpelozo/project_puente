"""Anonymity of intake and status requests (rule H3).

People who report harms may be identifiable from their IP address or browser
fingerprint, and logs are the usual place where that data leaks: access logs,
error trackers, crash dumps. Puente removes the identifying parts of the
request before any application code runs, so there is nothing to leak.

Two layers, each enough on its own:

1. :func:`scrub_scope` runs at the ASGI edge (see ``PuenteApp.__call__``). On
   private routes it sets ``scope["client"]`` to ``None`` and drops headers
   that carry addresses or fingerprints. Uvicorn writes its access line from
   the same ``scope`` dict after the response, so it logs an empty client.
2. :class:`AccessLogFilter` sits on the ``uvicorn.access`` logger. On private
   routes it blanks the client field and removes the query string from the
   logged path, in case the app is ever mounted under another ASGI wrapper
   that copies the scope.

ADR-0002 explains the trade-off: no IP-based rate limiting on intake.
"""

from __future__ import annotations

import logging
from collections.abc import MutableMapping
from typing import Any, Final

#: Route prefixes used by reporters. Hard-coded on purpose: this list must not
#: be weakened through configuration.
PRIVATE_PREFIXES: Final = ("/reportar", "/estado")

_DROPPED_HEADERS: Final = frozenset(
    {
        b"user-agent",
        b"referer",
        b"forwarded",
        b"x-forwarded-for",
        b"x-real-ip",
        b"x-client-ip",
        b"x-cluster-client-ip",
        b"true-client-ip",
        b"cf-connecting-ip",
        b"fastly-client-ip",
    }
)

#: User-Agent client hints (``sec-ch-ua``, ``sec-ch-ua-platform``...) are a
#: fingerprint split across several headers.
_DROPPED_HEADER_PREFIXES: Final = (b"sec-ch-ua",)


def is_private_path(path: str, root_path: str = "") -> bool:
    """Match on whole path segments, case-insensitively.

    ``/REPORTAR`` does not route anywhere, but its 404 would still be logged,
    so it is treated as private too. ``/reportarios`` is not private.
    """
    if root_path and path.startswith(root_path):
        path = path[len(root_path) :]
    lowered = path.lower()
    return any(lowered == p or lowered.startswith(p + "/") for p in PRIVATE_PREFIXES)


def _keep_header(name: bytes) -> bool:
    lowered = name.lower()
    if lowered in _DROPPED_HEADERS:
        return False
    return not lowered.startswith(_DROPPED_HEADER_PREFIXES)


def scrub_scope(scope: MutableMapping[str, Any]) -> bool:
    """Erase client address and fingerprint headers in place. Returns True if scrubbed.

    The mutation has to be in place: uvicorn keeps a reference to this dict
    and reads ``client`` from it when it writes the access log line.
    """
    if scope.get("type") not in {"http", "websocket"}:
        return False
    if not is_private_path(scope.get("path", ""), scope.get("root_path", "")):
        return False
    scope["client"] = None
    scope["headers"] = [(k, v) for k, v in scope.get("headers", []) if _keep_header(k)]
    return True


class AccessLogFilter(logging.Filter):
    """Second line of defence on uvicorn's access logger.

    Uvicorn logs ``'%s - "%s %s HTTP/%s" %d'`` with args
    ``(client, method, path_with_query, http_version, status)``.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        args = record.args
        if not isinstance(args, tuple) or len(args) != 5:
            return True
        _client, method, full_path, http_version, status = args
        path = str(full_path).split("?", 1)[0]
        if is_private_path(path):
            record.args = ("-", method, path, http_version, status)
        return True


def install_access_log_filter(logger_name: str = "uvicorn.access") -> None:
    """Attach the filter once, even if the app factory runs several times."""
    logger = logging.getLogger(logger_name)
    if not any(isinstance(f, AccessLogFilter) for f in logger.filters):
        logger.addFilter(AccessLogFilter())
