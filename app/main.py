from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import web
from app.config import settings

app = FastAPI(title=settings.app_name, debug=settings.debug)
app.mount("/static", StaticFiles(directory=web.DIR_APP / "static"), name="static")

# Páginas HTML. Cada funcionalidad registra aquí su router (API y páginas).
app.include_router(web.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
