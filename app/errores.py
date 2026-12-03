"""Errores de la aplicación.

En la API, toda respuesta de error es {codigo, mensaje, errores[]}: nunca trazas ni SQL.
`traducir_errores` la usan también los formularios, para no duplicar mensajes.
"""

import logging

from fastapi import FastAPI, Request
from fastapi.exception_handlers import (
    http_exception_handler,
    request_validation_exception_handler,
)
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)


class Duplicado(Exception):
    """Ya existe un registro con ese valor en un campo único."""

    def __init__(self, campo: str, detalle: str):
        super().__init__(detalle)
        self.campo = campo
        self.detalle = detalle


def detalle_de(error: dict) -> str:
    """Mensaje legible para un error de validación de Pydantic."""
    tipo = error["type"]
    contexto = error.get("ctx", {})
    if tipo == "missing":
        return "Campo obligatorio"
    if tipo == "enum":
        return "Valor fuera del catálogo"
    if tipo == "string_pattern_mismatch":
        return "Formato no válido"
    if tipo == "string_too_short":
        if contexto.get("min_length") == 1:
            return "Campo obligatorio"
        return f"Mínimo {contexto['min_length']} caracteres"
    if tipo == "string_too_long":
        return f"Máximo {contexto['max_length']} caracteres"
    return error["msg"]


def traducir_errores(errores) -> list[dict[str, str]]:
    """Convierte los errores de Pydantic en [{campo, detalle}]."""
    return [{"campo": str(error["loc"][-1]), "detalle": detalle_de(error)} for error in errores]


def es_api(request: Request) -> bool:
    return request.url.path.startswith("/api/")


def error_api(
    estado: int, codigo: str, mensaje: str, errores: list | None = None, headers=None
) -> JSONResponse:
    return JSONResponse(
        status_code=estado,
        content={"codigo": codigo, "mensaje": mensaje, "errores": errores or []},
        headers=headers,
    )


async def errores_de_validacion(request: Request, exc: RequestValidationError) -> Response:
    if not es_api(request):
        return await request_validation_exception_handler(request, exc)
    return error_api(422, "VALIDACION", "Los datos no son válidos", traducir_errores(exc.errors()))


async def error_duplicado(request: Request, exc: Duplicado) -> Response:
    errores = [{"campo": exc.campo, "detalle": exc.detalle}]
    return error_api(409, "DUPLICADO", "El registro ya existe", errores)


async def errores_http(request: Request, exc: StarletteHTTPException) -> Response:
    if not es_api(request):
        return await http_exception_handler(request, exc)
    return error_api(exc.status_code, "ERROR_HTTP", str(exc.detail), headers=exc.headers)


async def error_interno(request: Request, exc: Exception) -> Response:
    logger.exception("Error no controlado en %s", request.url.path)
    if es_api(request):
        return error_api(500, "ERROR_INTERNO", "Error interno del servidor")
    return PlainTextResponse("Error interno del servidor", status_code=500)


def registrar(app: FastAPI) -> None:
    app.add_exception_handler(RequestValidationError, errores_de_validacion)
    app.add_exception_handler(Duplicado, error_duplicado)
    app.add_exception_handler(StarletteHTTPException, errores_http)
    app.add_exception_handler(Exception, error_interno)
