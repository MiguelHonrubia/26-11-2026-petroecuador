"""Catálogo de productos combustibles: datos, API y páginas."""

import sqlite3
from contextlib import closing
from enum import StrEnum
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from pydantic import BaseModel, Field, ValidationError, ValidationInfo, field_validator
from pydantic_core import PydanticCustomError

from app.config import settings
from app.errores import Duplicado, traducir_errores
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


def unidades_permitidas(tipo: Tipo) -> list[Unidad]:
    """El GLP solo se mide en KG; el resto de tipos (líquidos), en GALON o BARRIL."""
    if tipo == Tipo.GLP:
        return [Unidad.KG]
    return [Unidad.GALON, Unidad.BARRIL]


class ProductoNuevo(BaseModel):
    """Datos de un alta: los usan la API y el formulario."""

    codigo: str = Field(pattern=r"^[A-Z]{3}-\d{3}$")
    nombre: str = Field(min_length=1, max_length=100)
    tipo: Tipo
    unidad: Unidad

    @field_validator("unidad")
    @classmethod
    def unidad_compatible_con_tipo(cls, unidad: Unidad, info: ValidationInfo) -> Unidad:
        tipo = info.data.get("tipo")  # no está si el tipo ya era inválido
        if tipo is not None and unidad not in unidades_permitidas(tipo):
            raise PydanticCustomError(
                "unidad_incompatible",
                "{tipo} solo se mide en {unidades}",
                {"tipo": tipo, "unidades": " o ".join(unidades_permitidas(tipo))},
            )
        return unidad


class Producto(ProductoNuevo):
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


class CodigoDuplicado(Duplicado):
    """Ya existe un producto con ese código."""

    def __init__(self, codigo: str):
        super().__init__("codigo", f"Ya existe un producto con el código {codigo}")


def crear_producto(nuevo: ProductoNuevo) -> Producto:
    """Da de alta un producto activo. Lanza CodigoDuplicado si el código ya existe."""
    producto = Producto(**nuevo.model_dump(), activo=True)
    try:
        with closing(conectar()) as conexion, conexion:
            conexion.execute(
                "INSERT INTO productos (codigo, nombre, tipo, unidad, activo)"
                " VALUES (:codigo, :nombre, :tipo, :unidad, :activo)",
                producto.model_dump(),
            )
    except sqlite3.IntegrityError as error:
        # La clave primaria es el código: el INSERT falla si ya existe.
        raise CodigoDuplicado(nuevo.codigo) from error
    return producto


router = APIRouter()


@router.get("/api/productos")
def api_listar_productos(tipo: Tipo | None = None) -> list[Producto]:
    return listar_productos(tipo)


@router.post("/api/productos", status_code=201)
def api_crear_producto(nuevo: ProductoNuevo) -> Producto:
    return crear_producto(nuevo)


@router.get("/productos", response_class=HTMLResponse, include_in_schema=False)
def pagina_listado(request: Request, tipo: str = "", nuevo: str = "") -> HTMLResponse:
    # nuevo: código recién dado de alta, que se resalta en la tabla.
    contexto = {"tipos": list(Tipo), "tipo": tipo, "productos": [], "error": None, "nuevo": nuevo}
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


def pagina_formulario(
    request: Request, valores: dict, errores: dict[str, str], estado: int = 200
) -> HTMLResponse:
    contexto = {
        "tipos": list(Tipo),
        "unidades": list(Unidad),
        "valores": valores,
        "errores": errores,
    }
    return templates.TemplateResponse(request, "productos/nuevo.html", contexto, status_code=estado)


@router.get("/productos/nuevo", response_class=HTMLResponse, include_in_schema=False)
def pagina_nuevo(request: Request) -> HTMLResponse:
    vacio = {"codigo": "", "nombre": "", "tipo": "", "unidad": ""}
    return pagina_formulario(request, vacio, {})


@router.post("/productos/nuevo", include_in_schema=False)
def pagina_crear(
    request: Request,
    codigo: Annotated[str, Form()] = "",
    nombre: Annotated[str, Form()] = "",
    tipo: Annotated[str, Form()] = "",
    unidad: Annotated[str, Form()] = "",
) -> Response:
    # Los campos llegan como texto sin validar: la validación es la misma que en la API.
    valores = {"codigo": codigo, "nombre": nombre, "tipo": tipo, "unidad": unidad}
    try:
        producto = crear_producto(ProductoNuevo(**valores))
    except ValidationError as error:
        errores = {e["campo"]: e["detalle"] for e in traducir_errores(error.errors())}
        return pagina_formulario(request, valores, errores, estado=422)
    except CodigoDuplicado as error:
        return pagina_formulario(request, valores, {error.campo: error.detalle}, estado=422)
    # Post/Redirect/Get: el código ya está validado (AAA-000), es seguro en la URL.
    return RedirectResponse(f"/productos?nuevo={producto.codigo}", status_code=303)
