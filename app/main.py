import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exception_handlers import (
    http_exception_handler,
    request_validation_exception_handler,
)
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import productos, web
from app.config import settings

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    productos.inicializar_bd()
    yield


app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)
app.mount("/static", StaticFiles(directory=web.DIR_APP / "static"), name="static")

# Páginas HTML. Cada funcionalidad registra aquí su router (API y páginas).
app.include_router(web.router)
app.include_router(productos.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# --- Errores: en la API siempre {codigo, mensaje, errores[]}, nunca trazas ni SQL ---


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


@app.exception_handler(RequestValidationError)
async def errores_de_validacion(request: Request, exc: RequestValidationError) -> Response:
    if not es_api(request):
        return await request_validation_exception_handler(request, exc)
    errores = [
        {
            "campo": str(error["loc"][-1]),
            "detalle": "Valor fuera del catálogo" if error["type"] == "enum" else error["msg"],
        }
        for error in exc.errors()
    ]
    return error_api(422, "VALIDACION", "Los datos no son válidos", errores)


@app.exception_handler(StarletteHTTPException)
async def errores_http(request: Request, exc: StarletteHTTPException) -> Response:
    if not es_api(request):
        return await http_exception_handler(request, exc)
    return error_api(exc.status_code, "ERROR_HTTP", str(exc.detail), headers=exc.headers)


@app.exception_handler(Exception)
async def error_interno(request: Request, exc: Exception) -> Response:
    logger.exception("Error no controlado en %s", request.url.path)
    if es_api(request):
        return error_api(500, "ERROR_INTERNO", "Error interno del servidor")
    return PlainTextResponse("Error interno del servidor", status_code=500)
