"""Catálogo de productos combustibles: datos, API y páginas."""

import sqlite3
from contextlib import closing
from enum import StrEnum

from fastapi import APIRouter, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel, Field, ValidationError, ValidationInfo, field_validator

from app.config import settings
from app.errores import errores_por_campo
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


class ProductoNuevo(BaseModel):
    """Datos de un alta: los mismos para la API y para el formulario."""

    codigo: str = Field(pattern=r"^[A-Z]{3}-[0-9]{3}$")
    nombre: str = Field(min_length=1, max_length=100)
    tipo: Tipo
    unidad: Unidad

    @field_validator("unidad")
    @classmethod
    def unidad_compatible_con_tipo(cls, unidad: Unidad, info: ValidationInfo) -> Unidad:
        tipo = info.data.get("tipo")  # ausente si el tipo ya era inválido
        if tipo is not None and (tipo is Tipo.GLP) != (unidad is Unidad.KG):
            raise ValueError("El GLP se mide en KG; el resto de tipos, en GALON o BARRIL")
        return unidad


class Producto(ProductoNuevo):
    activo: bool


MENSAJE_DUPLICADO = "Ya existe un producto con ese código"


class ProductoDuplicado(Exception):
    pass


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
    conexion = sqlite3.connect(settings.database_path)
    conexion.row_factory = sqlite3.Row
    return conexion


def inicializar() -> None:
    """Crea la tabla si no existe y carga la semilla solo si está vacía."""
    with closing(conectar()) as conexion, conexion:
        conexion.execute(
            "CREATE TABLE IF NOT EXISTS productos ("
            " codigo TEXT PRIMARY KEY,"
            " nombre TEXT NOT NULL,"
            " tipo TEXT NOT NULL,"
            " unidad TEXT NOT NULL,"
            " activo INTEGER NOT NULL)"
        )
        (total,) = conexion.execute("SELECT COUNT(*) FROM productos").fetchone()
        if total == 0:
            conexion.executemany(
                "INSERT INTO productos (codigo, nombre, tipo, unidad, activo)"
                " VALUES (?, ?, ?, ?, ?)",
                [(p.codigo, p.nombre, p.tipo, p.unidad, p.activo) for p in SEMILLA],
            )


def listar_productos(tipo: Tipo | None = None) -> list[Producto]:
    """Productos ordenados por código; si se indica tipo, solo los de ese tipo."""
    consulta = "SELECT codigo, nombre, tipo, unidad, activo FROM productos"
    parametros: tuple[str, ...] = ()
    if tipo is not None:
        consulta += " WHERE tipo = ?"
        parametros = (tipo,)
    consulta += " ORDER BY codigo"
    with closing(conectar()) as conexion:
        filas = conexion.execute(consulta, parametros).fetchall()
    return [Producto(**dict(fila)) for fila in filas]


def dar_de_alta(nuevo: ProductoNuevo) -> Producto:
    """Guarda un producto nuevo, activo. Lanza ProductoDuplicado si el código ya existe."""
    producto = Producto(**nuevo.model_dump(), activo=True)
    try:
        with closing(conectar()) as conexion, conexion:
            conexion.execute(
                "INSERT INTO productos (codigo, nombre, tipo, unidad, activo)"
                " VALUES (?, ?, ?, ?, ?)",
                (producto.codigo, producto.nombre, producto.tipo, producto.unidad, True),
            )
    except sqlite3.IntegrityError as error:
        raise ProductoDuplicado(producto.codigo) from error
    return producto


router = APIRouter()


@router.get("/api/productos", tags=["productos"])
def api_listar_productos(tipo: Tipo | None = None) -> list[Producto]:
    return listar_productos(tipo)


@router.post("/api/productos", status_code=201, tags=["productos"])
def api_alta_producto(nuevo: ProductoNuevo) -> Producto:
    return dar_de_alta(nuevo)


@router.get("/productos", response_class=HTMLResponse, include_in_schema=False)
def pagina_listado(request: Request, tipo: str = "", nuevo: str = "") -> HTMLResponse:
    # El desplegable envía tipo="" para «Todos». «nuevo» es el código recién dado de alta.
    contexto = {"tipos": list(Tipo), "tipo": tipo, "nuevo": nuevo, "productos": [], "error": None}
    estado = 200
    try:
        contexto["productos"] = listar_productos(Tipo(tipo) if tipo else None)
    except ValueError:
        contexto["error"] = "Valor fuera del catálogo"
        estado = 422
    # Con HTMX solo se devuelve la tabla, que sustituye a la actual.
    plantilla = (
        "productos/_tabla.html" if "HX-Request" in request.headers else "productos/listado.html"
    )
    return templates.TemplateResponse(request, plantilla, contexto, status_code=estado)


def pagina_formulario(
    request: Request, valores: dict[str, str], errores: dict[str, str], estado: int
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
    return pagina_formulario(request, valores={}, errores={}, estado=200)


@router.post("/productos/nuevo", include_in_schema=False)
async def pagina_alta(request: Request) -> Response:
    formulario = await request.form()
    valores = {campo: str(formulario.get(campo, "")) for campo in ProductoNuevo.model_fields}
    # Misma validación y misma función de alta que la API: aquí solo se traducen los errores.
    try:
        producto = dar_de_alta(ProductoNuevo.model_validate(valores))
    except ValidationError as error:
        errores = errores_por_campo(error.errors())
    except ProductoDuplicado:
        errores = [{"campo": "codigo", "detalle": MENSAJE_DUPLICADO}]
    else:
        return RedirectResponse(f"/productos?nuevo={producto.codigo}", status_code=303)
    por_campo = {error["campo"]: error["detalle"] for error in reversed(errores)}
    return pagina_formulario(request, valores, por_campo, estado=422)
