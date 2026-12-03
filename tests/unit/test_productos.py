import pytest
from pydantic import ValidationError

from app.productos import SEMILLA, Producto, ProductoNuevo, Tipo, Unidad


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


# --- Alta: regla tipo/unidad (CA-6) y formato de código (CA-2) ---


def nuevo(**cambios):
    datos = {"codigo": "DSL-002", "nombre": "Diésel industrial", "tipo": "DIESEL"}
    return ProductoNuevo(**(datos | {"unidad": "BARRIL"} | cambios))


def campos_con_error(error):
    return [e["loc"][-1] for e in error.value.errors()]


@pytest.mark.parametrize(
    ("tipo", "unidad"),
    [("GLP", "KG"), ("DIESEL", "GALON"), ("GASOLINA", "BARRIL"), ("JET_FUEL", "GALON")],
)
def test_unidades_compatibles_con_el_tipo(tipo, unidad):
    assert nuevo(tipo=tipo, unidad=unidad).unidad == unidad


@pytest.mark.parametrize(
    ("tipo", "unidad"),
    [("GLP", "GALON"), ("GLP", "BARRIL"), ("DIESEL", "KG"), ("JET_FUEL", "KG")],
)
def test_unidad_incompatible_da_error_en_unidad(tipo, unidad):
    with pytest.raises(ValidationError) as error:
        nuevo(tipo=tipo, unidad=unidad)

    assert campos_con_error(error) == ["unidad"]


def test_tipo_invalido_no_anade_error_de_unidad():
    with pytest.raises(ValidationError) as error:
        nuevo(tipo="KEROSENO", unidad="KG")

    assert campos_con_error(error) == ["tipo"]


@pytest.mark.parametrize("codigo", ["dsl-2", "DSL002", "DS-002", ""])
def test_alta_con_codigo_de_formato_incorrecto(codigo):
    with pytest.raises(ValidationError) as error:
        nuevo(codigo=codigo)

    assert campos_con_error(error) == ["codigo"]


def test_producto_nuevo_no_tiene_activo():
    assert "activo" not in nuevo().model_dump()
