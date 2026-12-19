"""Public pages that are not part of a reporter's flow."""

from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, PlainTextResponse

from puente.web.promises import TESTED_RULES
from puente.web.templating import templates_for

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    templates = templates_for(request.app.state.locale)
    return templates.TemplateResponse(request, "home.html", {"tested_rules": TESTED_RULES})


@router.get("/healthz", response_class=PlainTextResponse, include_in_schema=False)
async def healthz() -> str:
    return "ok"
