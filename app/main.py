from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles

from app import productos, web
from app.config import settings
from app.errores import errores_por_campo


@asynccontextmanager
async def lifespan(app: FastAPI):
    productos.inicializar()
    yield


app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)
app.mount("/static", StaticFiles(directory=web.DIR_APP / "static"), name="static")

# Páginas HTML. Cada funcionalidad registra aquí su router (API y páginas).
app.include_router(web.router)
app.include_router(productos.router)


def es_api(request: Request) -> bool:
    return request.url.path.startswith("/api/")


@app.exception_handler(RequestValidationError)
async def error_de_validacion(request: Request, exc: RequestValidationError) -> Response:
    if not es_api(request):
        return await request_validation_exception_handler(request, exc)
    return JSONResponse(
        status_code=422,
        content={
            "codigo": "VALIDACION",
            "mensaje": "Los datos no son válidos",
            "errores": errores_por_campo(exc.errors()),
        },
    )


@app.exception_handler(productos.ProductoDuplicado)
async def error_duplicado(request: Request, exc: productos.ProductoDuplicado) -> Response:
    return JSONResponse(
        status_code=409,
        content={
            "codigo": "DUPLICADO",
            "mensaje": productos.MENSAJE_DUPLICADO,
            "errores": [{"campo": "codigo", "detalle": productos.MENSAJE_DUPLICADO}],
        },
    )


@app.exception_handler(Exception)
async def error_inesperado(request: Request, exc: Exception) -> Response:
    # Nunca devolvemos el detalle de la excepción: puede contener trazas, rutas o SQL.
    if not es_api(request):
        return PlainTextResponse("Error interno del servidor", status_code=500)
    return JSONResponse(
        status_code=500,
        content={"codigo": "ERROR_INTERNO", "mensaje": "Error interno del servidor", "errores": []},
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
