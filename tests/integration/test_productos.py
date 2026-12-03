import sqlite3
from contextlib import closing

import pytest
from fastapi.testclient import TestClient

from app import productos
from app.main import app
from app.productos import (
    CodigoDuplicado,
    ProductoNuevo,
    Tipo,
    conectar,
    crear_producto,
    inicializar_bd,
    listar_productos,
)


@pytest.fixture
def client():
    # Con "with" se ejecuta el lifespan: crea la tabla y carga la semilla.
    with TestClient(app) as cliente:
        yield cliente


def contar_productos() -> int:
    with closing(conectar()) as conexion:
        return conexion.execute("SELECT COUNT(*) FROM productos").fetchone()[0]


# --- Semilla ---


def test_al_arrancar_con_la_tabla_vacia_se_carga_la_semilla(client):
    assert contar_productos() == 3


def test_arrancar_dos_veces_no_duplica_la_semilla(client):
    with TestClient(app):
        pass

    assert contar_productos() == 3


def test_si_la_tabla_tiene_datos_no_se_carga_la_semilla():
    inicializar_bd()
    with closing(conectar()) as conexion, conexion:
        conexion.execute("DELETE FROM productos")
        conexion.execute(
            "INSERT INTO productos VALUES ('PRU-001', 'Prueba', 'GLP', 'KG', 1)",
        )

    inicializar_bd()

    assert contar_productos() == 1


# --- Consulta ---


def codigos(productos) -> list[str]:
    return [producto.codigo for producto in productos]


def test_listar_sin_filtro_devuelve_todos_ordenados_por_codigo(client):
    assert codigos(listar_productos()) == ["DSL-001", "GAS-001", "GLP-001"]


def test_listar_filtrando_por_tipo(client):
    assert codigos(listar_productos(Tipo.DIESEL)) == ["DSL-001"]


def test_listar_tipo_sin_productos_devuelve_lista_vacia(client):
    assert listar_productos(Tipo.JET_FUEL) == []


# --- API ---


def test_api_lista_los_productos_ordenados_por_codigo(client):
    response = client.get("/api/productos")

    assert response.status_code == 200
    assert response.json() == [
        {
            "codigo": "DSL-001",
            "nombre": "Diésel premium",
            "tipo": "DIESEL",
            "unidad": "GALON",
            "activo": True,
        },
        {
            "codigo": "GAS-001",
            "nombre": "Gasolina extra",
            "tipo": "GASOLINA",
            "unidad": "GALON",
            "activo": True,
        },
        {
            "codigo": "GLP-001",
            "nombre": "GLP doméstico",
            "tipo": "GLP",
            "unidad": "KG",
            "activo": True,
        },
    ]


def test_api_filtra_por_tipo(client):
    response = client.get("/api/productos", params={"tipo": "DIESEL"})

    assert response.status_code == 200
    assert [producto["codigo"] for producto in response.json()] == ["DSL-001"]


def test_api_filtro_sin_coincidencias_devuelve_lista_vacia(client):
    response = client.get("/api/productos", params={"tipo": "JET_FUEL"})

    assert response.status_code == 200
    assert response.json() == []


# --- Errores de la API ---


def test_api_tipo_fuera_del_catalogo_devuelve_422_con_formato_comun(client):
    response = client.get("/api/productos", params={"tipo": "CARBON"})

    assert response.status_code == 422
    assert response.json() == {
        "codigo": "VALIDACION",
        "mensaje": "Los datos no son válidos",
        "errores": [{"campo": "tipo", "detalle": "Valor fuera del catálogo"}],
    }


def test_api_ruta_inexistente_usa_el_formato_comun(client):
    response = client.get("/api/no-existe")

    assert response.status_code == 404
    assert set(response.json()) == {"codigo", "mensaje", "errores"}


def test_api_error_interno_no_devuelve_trazas_ni_sql(monkeypatch):
    def fallar(tipo=None):
        raise sqlite3.OperationalError("no such column: SELECT codigo FROM productos")

    monkeypatch.setattr(productos, "listar_productos", fallar)

    with TestClient(app, raise_server_exceptions=False) as cliente:
        response = cliente.get("/api/productos")

    assert response.status_code == 500
    assert response.json() == {
        "codigo": "ERROR_INTERNO",
        "mensaje": "Error interno del servidor",
        "errores": [],
    }
    assert "SELECT" not in response.text
    assert "Traceback" not in response.text


# --- Página ---


def test_pagina_lista_los_productos_ordenados_por_codigo(client):
    response = client.get("/productos")

    assert response.status_code == 200
    html = response.text
    assert "<h1>Productos combustibles</h1>" in html
    assert '<select id="tipo" name="tipo"' in html
    assert 'hx-get="/productos"' in html
    assert 'hx-target="#tabla-productos"' in html
    for columna in ("Código", "Nombre", "Tipo", "Unidad"):
        assert f"<th>{columna}</th>" in html
    assert html.index("DSL-001") < html.index("GAS-001") < html.index("GLP-001")
    assert "<td>Diésel premium</td>" in html


def test_pagina_filtra_por_tipo_sin_javascript(client):
    html = client.get("/productos", params={"tipo": "DIESEL"}).text

    assert "DSL-001" in html
    assert "GAS-001" not in html
    assert "GLP-001" not in html
    assert '<option value="DIESEL" selected>' in html


def test_pagina_sin_coincidencias_muestra_mensaje(client):
    response = client.get("/productos", params={"tipo": "JET_FUEL"})

    assert response.status_code == 200
    assert "No hay productos de este tipo" in response.text
    assert "<table>" not in response.text


def test_el_menu_enlaza_a_productos(client):
    html = client.get("/").text

    assert '<a href="/productos">Productos</a>' in html


def test_pagina_opcion_todos_no_filtra(client):
    response = client.get("/productos", params={"tipo": ""})

    assert response.status_code == 200
    for codigo in ("DSL-001", "GAS-001", "GLP-001"):
        assert codigo in response.text


def test_pagina_con_htmx_devuelve_solo_la_tabla(client):
    response = client.get("/productos", params={"tipo": "DIESEL"}, headers={"HX-Request": "true"})

    assert response.status_code == 200
    assert "<table>" in response.text
    assert "DSL-001" in response.text
    assert "GAS-001" not in response.text
    assert "<html" not in response.text
    assert "<h1>" not in response.text


def test_pagina_tipo_invalido_devuelve_422_con_mensaje(client):
    response = client.get("/productos", params={"tipo": "CARBON"})

    assert response.status_code == 422
    assert "Elige un tipo del catálogo" in response.text
    assert 'aria-invalid="true"' in response.text
    assert "<table>" not in response.text
    assert "No hay productos de este tipo" not in response.text


# --- Alta: lógica ---

DSL_002 = {"codigo": "DSL-002", "nombre": "Diésel industrial", "tipo": "DIESEL", "unidad": "BARRIL"}


def test_crear_producto_lo_guarda_activo_y_en_su_posicion(client):
    creado = crear_producto(ProductoNuevo(**DSL_002))

    assert creado.activo is True
    assert codigos(listar_productos()) == ["DSL-001", "DSL-002", "GAS-001", "GLP-001"]


def test_crear_producto_duplicado_lanza_error_y_no_cambia_nada(client):
    with pytest.raises(CodigoDuplicado):
        crear_producto(ProductoNuevo(**(DSL_002 | {"codigo": "GAS-001"})))

    assert codigos(listar_productos()) == ["DSL-001", "GAS-001", "GLP-001"]
    assert listar_productos(Tipo.GASOLINA)[0].nombre == "Gasolina extra"


# --- Alta: API ---


def test_api_alta_valida_devuelve_201_y_aparece_en_su_posicion(client):
    response = client.post("/api/productos", json=DSL_002)

    assert response.status_code == 201
    assert response.json() == DSL_002 | {"activo": True}
    listado = client.get("/api/productos").json()
    assert [producto["codigo"] for producto in listado] == [
        "DSL-001",
        "DSL-002",
        "GAS-001",
        "GLP-001",
    ]


@pytest.mark.parametrize(
    "cambios, campo",
    [
        ({"codigo": "dsl-2"}, "codigo"),
        ({"tipo": "CARBON"}, "tipo"),
        ({"unidad": "LITRO"}, "unidad"),
        ({"nombre": ""}, "nombre"),
        ({"nombre": "x" * 101}, "nombre"),
        ({"tipo": "GLP", "unidad": "GALON"}, "unidad"),
        ({"tipo": "DIESEL", "unidad": "KG"}, "unidad"),
    ],
)
def test_api_alta_invalida_devuelve_422_con_el_error_en_el_campo(client, cambios, campo):
    response = client.post("/api/productos", json=DSL_002 | cambios)

    assert response.status_code == 422
    cuerpo = response.json()
    assert cuerpo["codigo"] == "VALIDACION"
    assert [error["campo"] for error in cuerpo["errores"]] == [campo]
    assert contar_productos() == 3


def test_api_alta_sin_campo_obligatorio_devuelve_422(client):
    datos = dict(DSL_002)
    del datos["unidad"]

    response = client.post("/api/productos", json=datos)

    assert response.status_code == 422
    assert response.json()["errores"] == [{"campo": "unidad", "detalle": "Campo obligatorio"}]


def test_api_alta_con_codigo_duplicado_devuelve_409_y_no_cambia_el_listado(client):
    antes = client.get("/api/productos").json()

    response = client.post("/api/productos", json=DSL_002 | {"codigo": "GAS-001"})

    assert response.status_code == 409
    assert response.json() == {
        "codigo": "DUPLICADO",
        "mensaje": "El registro ya existe",
        "errores": [{"campo": "codigo", "detalle": "Ya existe un producto con el código GAS-001"}],
    }
    assert client.get("/api/productos").json() == antes


# --- Alta: páginas ---


def test_el_listado_tiene_el_boton_nuevo_producto(client):
    html = client.get("/productos").text

    assert '<a href="/productos/nuevo" role="button">Nuevo producto</a>' in html


def test_formulario_de_alta_vacio(client):
    response = client.get("/productos/nuevo")

    assert response.status_code == 200
    html = response.text
    assert '<form method="post" action="/productos/nuevo">' in html
    for campo in ("codigo", "nombre"):
        assert f'<input id="{campo}" name="{campo}" value=""' in html
    for campo in ("tipo", "unidad"):
        assert f'<select id="{campo}" name="{campo}"' in html
    assert '<option value="JET_FUEL"' in html
    assert '<option value="BARRIL"' in html
    assert 'aria-invalid="true"' not in html


def test_formulario_alta_correcta_redirige_303_al_listado(client):
    response = client.post("/productos/nuevo", data=DSL_002, follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == "/productos?nuevo=DSL-002"
    assert contar_productos() == 4


def test_formulario_codigo_duplicado_vuelve_a_mostrar_el_formulario(client):
    datos = DSL_002 | {"codigo": "GAS-001", "nombre": "Mi <b>gasolina</b>"}

    response = client.post("/productos/nuevo", data=datos)

    assert response.status_code == 422
    html = response.text
    assert 'value="GAS-001" placeholder="GAS-001" aria-invalid="true"' in html
    assert '<small id="codigo-error">Ya existe un producto con el código GAS-001</small>' in html
    assert 'value="Mi &lt;b&gt;gasolina&lt;/b&gt;"' in html  # lo escrito, escapado
    assert '<option value="BARRIL" selected>' in html
    assert contar_productos() == 3


def test_formulario_glp_en_galon_marca_la_unidad(client):
    datos = DSL_002 | {"codigo": "GLP-002", "tipo": "GLP", "unidad": "GALON"}

    response = client.post("/productos/nuevo", data=datos)

    assert response.status_code == 422
    html = response.text
    assert '<select id="unidad" name="unidad" aria-invalid="true"' in html
    assert '<small id="unidad-error">GLP solo se mide en KG</small>' in html
    assert '<option value="GLP" selected>' in html
    assert 'id="codigo" name="codigo" value="GLP-002" placeholder="GAS-001" >' in html
    assert contar_productos() == 3


def test_formulario_vacio_marca_todos_los_campos(client):
    response = client.post("/productos/nuevo", data={})

    assert response.status_code == 422
    for campo in ("codigo", "nombre", "tipo", "unidad"):
        assert f'<small id="{campo}-error">' in response.text


def test_del_formulario_al_listado_con_el_nuevo_resaltado(client):
    response = client.post("/productos/nuevo", data=DSL_002)  # sigue la redirección

    assert response.status_code == 200
    assert str(response.url).endswith("/productos?nuevo=DSL-002")
    html = response.text
    assert html.count("<tr>") == 5  # cabecera + cuatro productos
    assert "<td><mark>DSL-002</mark></td>" in html
    assert "<td><mark>Diésel industrial</mark></td>" in html
    assert html.count("<mark>") == 4  # solo la fila nueva


def test_nuevo_con_codigo_inexistente_no_falla(client):
    response = client.get("/productos", params={"nuevo": "XXX-999"})

    assert response.status_code == 200
    assert "<mark>" not in response.text
