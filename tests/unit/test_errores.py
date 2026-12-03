import pytest
from pydantic import ValidationError

from app.errores import errores_por_campo
from app.productos import ProductoNuevo

VALIDO = {"codigo": "DSL-002", "nombre": "Diésel industrial", "tipo": "DIESEL", "unidad": "BARRIL"}


def errores(**cambios):
    datos = {k: v for k, v in (VALIDO | cambios).items() if v is not None}
    with pytest.raises(ValidationError) as error:
        ProductoNuevo(**datos)
    return errores_por_campo(error.value.errors())


def test_campo_ausente():
    assert errores(nombre=None) == [{"campo": "nombre", "detalle": "Campo obligatorio"}]


def test_texto_vacio():
    assert errores(nombre="") == [{"campo": "nombre", "detalle": "Campo obligatorio"}]


def test_texto_demasiado_largo():
    assert errores(nombre="x" * 101) == [{"campo": "nombre", "detalle": "Máximo 100 caracteres"}]


def test_formato_de_codigo():
    assert errores(codigo="dsl-2") == [
        {"campo": "codigo", "detalle": "Formato AAA-000 (ej. GAS-001)"}
    ]


def test_valor_fuera_del_catalogo():
    assert errores(unidad="LITRO") == [{"campo": "unidad", "detalle": "Valor fuera del catálogo"}]


def test_regla_de_negocio_usa_su_propio_mensaje():
    assert errores(tipo="GLP", unidad="GALON") == [
        {
            "campo": "unidad",
            "detalle": "El GLP se mide en KG; el resto de tipos, en GALON o BARRIL",
        }
    ]


def test_otro_error_da_un_mensaje_generico_sin_detalles_internos():
    assert errores(nombre=123) == [{"campo": "nombre", "detalle": "Valor no válido"}]


def test_campos_vacios_son_obligatorios():
    assert errores(codigo="", tipo="") == [
        {"campo": "codigo", "detalle": "Campo obligatorio"},
        {"campo": "tipo", "detalle": "Campo obligatorio"},
    ]
