import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import productos
from app.config import settings
from app.main import app
from app.productos import (
    ProductoDuplicado,
    ProductoNuevo,
    Tipo,
    dar_de_alta,
    inicializar,
    listar_productos,
)


@pytest.fixture(autouse=True)
def bd_temporal(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "test.db"))


@pytest.fixture
def client():
    with TestClient(app) as client:  # el "with" ejecuta el arranque (lifespan) y la semilla
        yield client


def codigos(lista):
    return [p.codigo for p in lista]


# --- Semilla ---


def test_el_arranque_carga_la_semilla(client):
    assert codigos(listar_productos()) == ["DSL-001", "GAS-001", "GLP-001"]


def test_arrancar_dos_veces_no_duplica_la_semilla():
    with TestClient(app):
        pass
    with TestClient(app):
        pass

    assert len(listar_productos()) == 3


def test_la_semilla_no_se_carga_si_ya_hay_datos():
    inicializar()
    with productos.conectar() as conexion:
        conexion.execute("DELETE FROM productos WHERE codigo != 'GAS-001'")
    conexion.close()

    inicializar()

    assert codigos(listar_productos()) == ["GAS-001"]


# --- listar_productos ---


def test_listar_sin_filtro_ordena_por_codigo():
    inicializar()

    assert codigos(listar_productos()) == ["DSL-001", "GAS-001", "GLP-001"]


def test_listar_filtra_por_tipo():
    inicializar()

    assert codigos(listar_productos(Tipo.DIESEL)) == ["DSL-001"]


def test_listar_sin_coincidencias_devuelve_lista_vacia():
    inicializar()

    assert listar_productos(Tipo.JET_FUEL) == []


# --- API ---


def test_api_lista_ordenada_por_codigo(client):
    response = client.get("/api/productos")

    assert response.status_code == 200
    assert [p["codigo"] for p in response.json()] == ["DSL-001", "GAS-001", "GLP-001"]
    assert response.json()[0] == {
        "codigo": "DSL-001",
        "nombre": "Diésel premium",
        "tipo": "DIESEL",
        "unidad": "GALON",
        "activo": True,
    }


def test_api_filtra_por_tipo(client):
    response = client.get("/api/productos", params={"tipo": "DIESEL"})

    assert response.status_code == 200
    assert [p["codigo"] for p in response.json()] == ["DSL-001"]


def test_api_tipo_invalido_devuelve_422_con_formato_comun(client):
    response = client.get("/api/productos", params={"tipo": "KEROSENO"})

    assert response.status_code == 422
    assert response.json() == {
        "codigo": "VALIDACION",
        "mensaje": "Los datos no son válidos",
        "errores": [{"campo": "tipo", "detalle": "Valor fuera del catálogo"}],
    }


def test_api_sin_coincidencias_devuelve_lista_vacia(client):
    response = client.get("/api/productos", params={"tipo": "JET_FUEL"})

    assert response.status_code == 200
    assert response.json() == []


def test_api_error_inesperado_no_filtra_detalles_internos(monkeypatch):
    def falla(tipo=None):
        raise sqlite3.OperationalError("near SELECT: syntax error in C:/app/productos.db")

    monkeypatch.setattr(productos, "listar_productos", falla)
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/api/productos")

    assert response.status_code == 500
    assert response.json() == {
        "codigo": "ERROR_INTERNO",
        "mensaje": "Error interno del servidor",
        "errores": [],
    }
    for filtrado in ("Traceback", "SELECT", "productos.db"):
        assert filtrado not in response.text


def test_error_inesperado_fuera_de_la_api_es_texto_sin_detalles(monkeypatch):
    def falla(tipo=None):
        raise sqlite3.OperationalError("near SELECT: syntax error")

    monkeypatch.setattr(productos, "listar_productos", falla)
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/productos")

    assert response.status_code == 500
    assert "SELECT" not in response.text


# --- Página ---


def filas(html):
    return [codigo for codigo in ("DSL-001", "GAS-001", "GLP-001") if f"<td>{codigo}</td>" in html]


def test_pagina_muestra_la_tabla_ordenada(client):
    response = client.get("/productos")

    assert response.status_code == 200
    html = response.text
    assert "<h1>Productos combustibles</h1>" in html
    assert "<th>Código</th><th>Nombre</th><th>Tipo</th><th>Unidad</th>" in html
    assert html.index("DSL-001") < html.index("GAS-001") < html.index("GLP-001")
    assert "<td>Diésel premium</td>" in html
    assert 'hx-get="/productos"' in html


def test_pagina_filtra_sin_javascript(client):
    response = client.get("/productos", params={"tipo": "DIESEL"})

    assert response.status_code == 200
    assert filas(response.text) == ["DSL-001"]
    assert '<option value="DIESEL" selected>' in response.text


def test_pagina_con_htmx_devuelve_solo_la_tabla(client):
    response = client.get("/productos", params={"tipo": "DIESEL"}, headers={"HX-Request": "true"})

    assert response.status_code == 200
    assert filas(response.text) == ["DSL-001"]
    assert "<html" not in response.text
    assert "<h1>" not in response.text


def test_pagina_sin_coincidencias_muestra_mensaje(client):
    response = client.get("/productos", params={"tipo": "JET_FUEL"})

    assert response.status_code == 200
    assert "No hay productos de este tipo" in response.text
    assert "<table>" not in response.text


def test_pagina_tipo_vacio_muestra_todos(client):
    response = client.get("/productos", params={"tipo": ""})

    assert filas(response.text) == ["DSL-001", "GAS-001", "GLP-001"]


def test_pagina_tipo_invalido_devuelve_422(client):
    response = client.get("/productos", params={"tipo": "<b>KEROSENO</b>"})

    assert response.status_code == 422
    assert 'aria-invalid="true"' in response.text
    assert "Valor fuera del catálogo" in response.text
    assert "<b>KEROSENO</b>" not in response.text


def test_menu_tiene_enlace_a_productos(client):
    for ruta in ("/", "/productos"):
        assert '<a href="/productos">Productos</a>' in client.get(ruta).text


# --- dar_de_alta ---


def producto_nuevo(**cambios):
    datos = {"codigo": "DSL-002", "nombre": "Diésel industrial", "tipo": "DIESEL"}
    return ProductoNuevo(**(datos | {"unidad": "BARRIL"} | cambios))


def test_dar_de_alta_guarda_el_producto_activo():
    inicializar()

    producto = dar_de_alta(producto_nuevo())

    assert producto.activo is True
    assert codigos(listar_productos()) == ["DSL-001", "DSL-002", "GAS-001", "GLP-001"]


def test_dar_de_alta_con_codigo_existente_no_cambia_el_catalogo():
    inicializar()

    with pytest.raises(ProductoDuplicado):
        dar_de_alta(producto_nuevo(codigo="GAS-001"))

    assert [p.nombre for p in listar_productos()] == [
        "Diésel premium",
        "Gasolina extra",
        "GLP doméstico",
    ]


# --- API de alta ---

DSL_002 = {"codigo": "DSL-002", "nombre": "Diésel industrial", "tipo": "DIESEL", "unidad": "BARRIL"}


def errores_de(response):
    return {error["campo"]: error["detalle"] for error in response.json()["errores"]}


def test_api_alta_valida_aparece_en_el_listado(client):
    response = client.post("/api/productos", json=DSL_002)

    assert response.status_code == 201
    assert response.json() == DSL_002 | {"activo": True}
    listado = [p["codigo"] for p in client.get("/api/productos").json()]
    assert listado == ["DSL-001", "DSL-002", "GAS-001", "GLP-001"]


def test_api_alta_ignora_activo_enviado_por_el_cliente(client):
    response = client.post("/api/productos", json=DSL_002 | {"activo": False})

    assert response.json()["activo"] is True


def test_api_alta_codigo_con_formato_incorrecto(client):
    response = client.post("/api/productos", json=DSL_002 | {"codigo": "dsl-2"})

    assert response.status_code == 422
    assert response.json()["codigo"] == "VALIDACION"
    assert errores_de(response) == {"codigo": "Formato AAA-000 (ej. GAS-001)"}


def test_api_alta_codigo_duplicado_devuelve_409(client):
    antes = client.get("/api/productos").json()

    response = client.post("/api/productos", json=DSL_002 | {"codigo": "GAS-001"})

    assert response.status_code == 409
    assert response.json() == {
        "codigo": "DUPLICADO",
        "mensaje": "Ya existe un producto con ese código",
        "errores": [{"campo": "codigo", "detalle": "Ya existe un producto con ese código"}],
    }
    assert client.get("/api/productos").json() == antes


@pytest.mark.parametrize(("campo", "valor"), [("tipo", "KEROSENO"), ("unidad", "LITRO")])
def test_api_alta_fuera_del_catalogo(client, campo, valor):
    response = client.post("/api/productos", json=DSL_002 | {campo: valor})

    assert response.status_code == 422
    assert errores_de(response) == {campo: "Valor fuera del catálogo"}


@pytest.mark.parametrize("nombre", ["", "x" * 101])
def test_api_alta_nombre_invalido(client, nombre):
    response = client.post("/api/productos", json=DSL_002 | {"nombre": nombre})

    assert response.status_code == 422
    assert list(errores_de(response)) == ["nombre"]


@pytest.mark.parametrize(("tipo", "unidad"), [("GLP", "GALON"), ("DIESEL", "KG")])
def test_api_alta_unidad_incompatible(client, tipo, unidad):
    response = client.post("/api/productos", json=DSL_002 | {"tipo": tipo, "unidad": unidad})

    assert response.status_code == 422
    assert list(errores_de(response)) == ["unidad"]


def test_api_alta_sin_campo_obligatorio(client):
    sin_nombre = {k: v for k, v in DSL_002.items() if k != "nombre"}

    response = client.post("/api/productos", json=sin_nombre)

    assert response.status_code == 422
    assert errores_de(response) == {"nombre": "Campo obligatorio"}


# --- Formulario de alta ---


def test_formulario_de_alta_muestra_los_campos(client):
    response = client.get("/productos/nuevo")

    assert response.status_code == 200
    for campo in ("codigo", "nombre", "tipo", "unidad"):
        assert f'name="{campo}"' in response.text
    assert '<option value="BARRIL"' in response.text
    assert "aria-invalid" not in response.text


def test_listado_tiene_boton_nuevo_producto(client):
    html = client.get("/productos").text

    assert '<a href="/productos/nuevo" role="button">Nuevo producto</a>' in html


def test_formulario_valido_redirige_al_listado_con_el_nuevo_resaltado(client):
    response = client.post("/productos/nuevo", data=DSL_002, follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == "/productos?nuevo=DSL-002"

    html = client.get(response.headers["location"]).text
    assert filas(html) == ["DSL-001", "GAS-001", "GLP-001"]  # los de la semilla siguen
    assert "<mark>DSL-002</mark>" in html
    assert html.index("DSL-001") < html.index("DSL-002") < html.index("GAS-001")
    assert html.count("<mark>") == 2  # solo la fila nueva: código y nombre


def test_formulario_con_codigo_duplicado(client):
    response = client.post("/productos/nuevo", data=DSL_002 | {"codigo": "GAS-001"})

    assert response.status_code == 422
    html = response.text
    assert 'value="GAS-001"' in html
    assert 'value="Diésel industrial"' in html
    assert '<option value="BARRIL" selected>' in html
    assert 'name="codigo" value="GAS-001" placeholder="GAS-001" aria-invalid="true"' in html
    assert '<small id="codigo-error">Ya existe un producto con ese código</small>' in html
    assert html.count('aria-invalid="true"') == 1


def test_formulario_glp_en_galones_da_el_mismo_error_que_la_api(client):
    datos = {"codigo": "GLP-002", "nombre": "GLP industrial", "tipo": "GLP", "unidad": "GALON"}

    pagina = client.post("/productos/nuevo", data=datos)
    api = client.post("/api/productos", json=datos)

    assert pagina.status_code == 422
    assert '<select id="unidad" name="unidad" aria-invalid="true"' in pagina.text
    assert f'<small id="unidad-error">{errores_de(api)["unidad"]}</small>' in pagina.text
    assert '<option value="GLP" selected>' in pagina.text


def test_formulario_vacio_marca_todos_los_campos(client):
    response = client.post("/productos/nuevo", data={})

    assert response.status_code == 422
    assert response.text.count('aria-invalid="true"') == 4
    assert response.text.count("Campo obligatorio") == 4


def test_formulario_escapa_lo_que_escribe_el_usuario(client):
    response = client.post(
        "/productos/nuevo", data=DSL_002 | {"codigo": '"><script>alert(1)</script>'}
    )

    assert response.status_code == 422
    assert "<script>alert(1)</script>" not in response.text
