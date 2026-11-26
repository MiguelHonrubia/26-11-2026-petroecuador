"""Páginas HTML de la aplicación (Jinja2 + HTMX + Pico.css)."""

from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.config import settings

DIR_APP = Path(__file__).parent

# Jinja2 escapa el HTML por defecto (protección frente a XSS). No lo desactives.
templates = Jinja2Templates(directory=DIR_APP / "templates")
templates.env.globals["app_name"] = settings.app_name

router = APIRouter(include_in_schema=False)


@router.get("/", response_class=HTMLResponse)
def inicio(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "inicio.html")
