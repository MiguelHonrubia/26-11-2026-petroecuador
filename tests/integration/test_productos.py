import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import productos
from app.config import settings
from app.main import app
from app.productos import Tipo, inicializar, listar_productos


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
