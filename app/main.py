from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import errores, productos, web
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    productos.inicializar_bd()
    yield


app = FastAPI(title=settings.app_name, debug=settings.debug, lifespan=lifespan)
app.mount("/static", StaticFiles(directory=web.DIR_APP / "static"), name="static")
errores.registrar(app)

# Páginas HTML. Cada funcionalidad registra aquí su router (API y páginas).
app.include_router(web.router)
app.include_router(productos.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
