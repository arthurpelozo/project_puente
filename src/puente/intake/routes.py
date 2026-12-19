"""Intake routes. Phase 0 only announces that reporting is not open yet."""

from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from puente.web.templating import templates_for

router = APIRouter(prefix="/reportar")


@router.get("/", response_class=HTMLResponse)
async def intake_start(request: Request) -> HTMLResponse:
    templates = templates_for(request.app.state.locale)
    return templates.TemplateResponse(request, "closed.html", {"section": "intake"})
