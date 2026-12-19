"""Application factory.

Run with ``uvicorn puente.web.app:create_app --factory``.
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.staticfiles import StaticFiles
from starlette.types import Receive, Scope, Send

from puente import __version__
from puente.config import Settings, get_settings
from puente.intake.routes import router as intake_router
from puente.status.routes import router as status_router
from puente.web.pages import router as pages_router
from puente.web.privacy import install_access_log_filter, scrub_scope
from puente.web.security import SecurityHeadersMiddleware
from puente.web.templating import templates_for


class PuenteApp(FastAPI):
    """FastAPI with the H3 scrub applied before anything else sees the request.

    Starlette always places its own error middleware outside user middleware,
    so the scrub lives here, at the very top of the call chain.
    """

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        scrub_scope(scope)
        await super().__call__(scope, receive, send)


def create_app(settings: Settings | None = None) -> PuenteApp:
    settings = settings or get_settings()

    app = PuenteApp(
        title="Puente",
        version=__version__,
        # The interactive API docs load Swagger UI and ReDoc from a CDN,
        # which rule H2 forbids. Puente is an HTML app; it needs neither.
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    app.state.settings = settings
    app.state.locale = settings.default_locale

    app.add_middleware(SecurityHeadersMiddleware)
    app.mount("/static", StaticFiles(packages=[("puente.web", "static")]), name="static")
    app.include_router(pages_router)
    app.include_router(intake_router)
    app.include_router(status_router)

    app.add_exception_handler(StarletteHTTPException, _http_error)
    app.add_exception_handler(Exception, _server_error)

    install_access_log_filter()
    return app


async def _http_error(request: Request, exc: Exception) -> HTMLResponse | PlainTextResponse:
    status_code = exc.status_code if isinstance(exc, StarletteHTTPException) else 500
    return _error_page(request, status_code)


async def _server_error(request: Request, exc: Exception) -> HTMLResponse | PlainTextResponse:
    return _error_page(request, 500)


def _error_page(request: Request, status_code: int) -> HTMLResponse | PlainTextResponse:
    if request.url.path.startswith("/static/"):
        # Missing assets get a bare response; no point rendering a page.
        return PlainTextResponse(str(status_code), status_code=status_code)
    templates = templates_for(request.app.state.locale)
    return templates.TemplateResponse(
        request, "error.html", {"status_code": status_code}, status_code=status_code
    )
