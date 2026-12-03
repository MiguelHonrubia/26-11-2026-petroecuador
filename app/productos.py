"""Catálogo de productos combustibles: datos, API y páginas."""

import sqlite3
from contextlib import closing
from enum import StrEnum

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from app.config import settings
from app.web import templates


class Tipo(StrEnum):
    GASOLINA = "GASOLINA"
    DIESEL = "DIESEL"
    JET_FUEL = "JET_FUEL"
    GLP = "GLP"


class Unidad(StrEnum):
    GALON = "GALON"
    BARRIL = "BARRIL"
    KG = "KG"


class Producto(BaseModel):
    codigo: str = Field(pattern=r"^[A-Z]{3}-\d{3}$")
    nombre: str = Field(min_length=1, max_length=100)
    tipo: Tipo
    unidad: Unidad
    activo: bool


SEMILLA = [
    Producto(
        codigo="GAS-001",
        nombre="Gasolina extra",
        tipo=Tipo.GASOLINA,
        unidad=Unidad.GALON,
        activo=True,
    ),
    Producto(
        codigo="DSL-001",
        nombre="Diésel premium",
        tipo=Tipo.DIESEL,
        unidad=Unidad.GALON,
        activo=True,
    ),
    Producto(
        codigo="GLP-001", nombre="GLP doméstico", tipo=Tipo.GLP, unidad=Unidad.KG, activo=True
    ),
]


def conectar() -> sqlite3.Connection:
    conexion = sqlite3.connect(settings.db_path)
    conexion.row_factory = sqlite3.Row
    return conexion


def inicializar_bd() -> None:
    """Crea la tabla si no existe y carga la semilla solo si está vacía."""
    with closing(conectar()) as conexion, conexion:
        conexion.execute(
            """
            CREATE TABLE IF NOT EXISTS productos (
                codigo TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                tipo TEXT NOT NULL,
                unidad TEXT NOT NULL,
                activo INTEGER NOT NULL
            )
            """
        )
        (total,) = conexion.execute("SELECT COUNT(*) FROM productos").fetchone()
        if total == 0:
            conexion.executemany(
                "INSERT INTO productos (codigo, nombre, tipo, unidad, activo)"
                " VALUES (:codigo, :nombre, :tipo, :unidad, :activo)",
                [producto.model_dump() for producto in SEMILLA],
            )


def listar_productos(tipo: Tipo | None = None) -> list[Producto]:
    """Productos ordenados por código; si se indica un tipo, solo los de ese tipo."""
    with closing(conectar()) as conexion:
        filas = conexion.execute(
            "SELECT codigo, nombre, tipo, unidad, activo FROM productos"
            " WHERE :tipo IS NULL OR tipo = :tipo"
            " ORDER BY codigo",
            {"tipo": tipo},
        ).fetchall()
    return [Producto(**fila) for fila in filas]


router = APIRouter()


@router.get("/api/productos")
def api_listar_productos(tipo: Tipo | None = None) -> list[Producto]:
    return listar_productos(tipo)


@router.get("/productos", response_class=HTMLResponse, include_in_schema=False)
def pagina_listado(request: Request, tipo: str = "") -> HTMLResponse:
    contexto = {"tipos": list(Tipo), "tipo": tipo, "productos": [], "error": None}
    estado = 200
    try:
        # "" es la opción «Todos» del desplegable: sin filtro.
        contexto["productos"] = listar_productos(Tipo(tipo) if tipo else None)
    except ValueError:
        contexto["error"] = "Elige un tipo del catálogo"
        estado = 422
    # Con HTMX solo se devuelve la tabla, que sustituye a la actual.
    plantilla = (
        "productos/_tabla.html" if request.headers.get("HX-Request") else "productos/listado.html"
    )
    return templates.TemplateResponse(request, plantilla, contexto, status_code=estado)
