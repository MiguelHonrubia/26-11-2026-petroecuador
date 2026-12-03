import pytest
from pydantic import BaseModel, Field, ValidationError

from app.errores import Duplicado, traducir_errores
from app.productos import Tipo


class Ejemplo(BaseModel):
    codigo: str = Field(pattern=r"^[A-Z]{3}-\d{3}$")
    nombre: str = Field(min_length=1, max_length=5)
    corto: str = Field(default="abc", min_length=3)
    tipo: Tipo


def errores_de(**datos) -> list[dict[str, str]]:
    with pytest.raises(ValidationError) as error:
        Ejemplo(**datos)
    return traducir_errores(error.value.errors())


def test_campo_obligatorio():
    assert {"campo": "tipo", "detalle": "Campo obligatorio"} in errores_de(
        codigo="GAS-001", nombre="x"
    )


@pytest.mark.parametrize(
    "datos, esperado",
    [
        ({"codigo": "gas"}, {"campo": "codigo", "detalle": "Formato no válido"}),
        ({"nombre": ""}, {"campo": "nombre", "detalle": "Campo obligatorio"}),
        ({"nombre": "123456"}, {"campo": "nombre", "detalle": "Máximo 5 caracteres"}),
        ({"corto": "a"}, {"campo": "corto", "detalle": "Mínimo 3 caracteres"}),
        ({"tipo": "CARBON"}, {"campo": "tipo", "detalle": "Valor fuera del catálogo"}),
    ],
)
def test_mensajes_legibles_por_tipo_de_error(datos, esperado):
    validos = {"codigo": "GAS-001", "nombre": "x", "tipo": "GLP"}

    assert errores_de(**(validos | datos)) == [esperado]


def test_otros_errores_usan_el_mensaje_de_pydantic():
    errores = traducir_errores([{"type": "otro", "loc": ("body", "x"), "msg": "Algo falla"}])

    assert errores == [{"campo": "x", "detalle": "Algo falla"}]


def test_duplicado_guarda_campo_y_detalle():
    error = Duplicado("codigo", "Ya existe")

    assert (error.campo, error.detalle, str(error)) == ("codigo", "Ya existe", "Ya existe")
