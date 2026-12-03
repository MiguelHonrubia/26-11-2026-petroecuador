import pytest
from pydantic import ValidationError

from app.productos import SEMILLA, Producto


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
