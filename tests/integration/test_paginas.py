from fastapi.testclient import TestClient

from app.config import settings
from app.main import app

client = TestClient(app)


def test_inicio_muestra_la_pagina_con_el_nombre_de_la_app():
    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert f"<h1>{settings.app_name}</h1>" in response.text


def test_las_paginas_cargan_htmx_y_pico_desde_la_propia_app():
    html = client.get("/").text

    assert 'src="/static/htmx.min.js"' in html
    assert 'href="/static/pico.classless.min.css"' in html


def test_los_ficheros_estaticos_se_sirven():
    assert client.get("/static/htmx.min.js").status_code == 200
    assert client.get("/static/pico.classless.min.css").status_code == 200
