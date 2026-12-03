import pytest
from pydantic import ValidationError

from app.productos import SEMILLA, Producto, Tipo, Unidad


def producto(**cambios):
    datos = {
        "codigo": "GAS-001",
        "nombre": "Gasolina extra",
        "tipo": "GASOLINA",
        "unidad": "GALON",
        "activo": True,
    }
    return Producto(**(datos | cambios))


def test_producto_valido():
    p = producto()

    assert p.tipo is Tipo.GASOLINA
    assert p.unidad is Unidad.GALON


@pytest.mark.parametrize("codigo", ["gas-001", "GAS001", "GA-001", "GAS-01", "GAS-0011"])
def test_codigo_con_formato_incorrecto(codigo):
    with pytest.raises(ValidationError):
        producto(codigo=codigo)


@pytest.mark.parametrize("nombre", ["", "x" * 101])
def test_nombre_fuera_de_longitud(nombre):
    with pytest.raises(ValidationError):
        producto(nombre=nombre)


def test_tipo_y_unidad_fuera_del_catalogo():
    with pytest.raises(ValidationError):
        producto(tipo="KEROSENO")
    with pytest.raises(ValidationError):
        producto(unidad="LITRO")


def test_semilla_tiene_los_tres_productos_del_ticket():
    assert [p.codigo for p in SEMILLA] == ["GAS-001", "DSL-001", "GLP-001"]
