import pytest
from pydantic import ValidationError

from app.productos import SEMILLA, Producto, ProductoNuevo


def datos_validos(**cambios) -> dict:
    return {
        "codigo": "GAS-001",
        "nombre": "Gasolina extra",
        "tipo": "GASOLINA",
        "unidad": "GALON",
        "activo": True,
    } | cambios


def test_producto_valido():
    producto = Producto(**datos_validos())

    assert producto.codigo == "GAS-001"


@pytest.mark.parametrize("codigo", ["gas-001", "GAS001", "GA-001", "GAS-01", "GAS-0011"])
def test_codigo_con_formato_incorrecto(codigo):
    with pytest.raises(ValidationError):
        Producto(**datos_validos(codigo=codigo))


@pytest.mark.parametrize("nombre", ["", "x" * 101])
def test_nombre_fuera_de_longitud(nombre):
    with pytest.raises(ValidationError):
        Producto(**datos_validos(nombre=nombre))


@pytest.mark.parametrize("campo, valor", [("tipo", "CARBON"), ("unidad", "LITRO")])
def test_tipo_y_unidad_deben_ser_del_catalogo(campo, valor):
    with pytest.raises(ValidationError):
        Producto(**datos_validos(**{campo: valor}))


def test_la_semilla_tiene_los_tres_productos_del_ticket():
    assert [producto.codigo for producto in SEMILLA] == ["GAS-001", "DSL-001", "GLP-001"]


# --- Alta: ProductoNuevo ---


def alta(**cambios) -> dict:
    return {
        "codigo": "DSL-002",
        "nombre": "Diésel industrial",
        "tipo": "DIESEL",
        "unidad": "BARRIL",
    } | cambios


def campos_con_error(error: ValidationError) -> list[str]:
    return [str(detalle["loc"][-1]) for detalle in error.errors()]


def test_alta_valida():
    assert ProductoNuevo(**alta()).codigo == "DSL-002"


@pytest.mark.parametrize("codigo", ["dsl-2", "DSL002", "DS-002", "DSL-0002", ""])
def test_alta_codigo_con_formato_incorrecto(codigo):
    with pytest.raises(ValidationError) as error:
        ProductoNuevo(**alta(codigo=codigo))

    assert campos_con_error(error.value) == ["codigo"]


@pytest.mark.parametrize("nombre", ["", "x" * 101])
def test_alta_nombre_fuera_de_longitud(nombre):
    with pytest.raises(ValidationError) as error:
        ProductoNuevo(**alta(nombre=nombre))

    assert campos_con_error(error.value) == ["nombre"]


@pytest.mark.parametrize("campo, valor", [("tipo", "CARBON"), ("unidad", "LITRO")])
def test_alta_tipo_y_unidad_del_catalogo(campo, valor):
    with pytest.raises(ValidationError) as error:
        ProductoNuevo(**alta(**{campo: valor}))

    assert campos_con_error(error.value) == [campo]


def test_alta_campos_obligatorios():
    with pytest.raises(ValidationError) as error:
        ProductoNuevo()

    assert sorted(campos_con_error(error.value)) == ["codigo", "nombre", "tipo", "unidad"]


@pytest.mark.parametrize(
    "tipo, unidad",
    [("GLP", "KG"), ("GASOLINA", "GALON"), ("DIESEL", "BARRIL"), ("JET_FUEL", "GALON")],
)
def test_unidad_compatible_con_el_tipo(tipo, unidad):
    assert ProductoNuevo(**alta(codigo="XXX-001", tipo=tipo, unidad=unidad)).unidad == unidad


@pytest.mark.parametrize(
    "tipo, unidad",
    [("GLP", "GALON"), ("GLP", "BARRIL"), ("DIESEL", "KG"), ("GASOLINA", "KG"), ("JET_FUEL", "KG")],
)
def test_unidad_incompatible_con_el_tipo_falla_en_unidad(tipo, unidad):
    with pytest.raises(ValidationError) as error:
        ProductoNuevo(**alta(tipo=tipo, unidad=unidad))

    assert campos_con_error(error.value) == ["unidad"]
    assert error.value.errors()[0]["msg"].startswith(f"{tipo} solo se mide en")


def test_tipo_invalido_no_anade_error_de_unidad():
    with pytest.raises(ValidationError) as error:
        ProductoNuevo(**alta(tipo="CARBON", unidad="KG"))

    assert campos_con_error(error.value) == ["tipo"]
