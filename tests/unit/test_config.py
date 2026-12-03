from app.config import Settings


def test_valores_por_defecto(monkeypatch):
    monkeypatch.delenv("APP_NAME", raising=False)
    monkeypatch.delenv("DEBUG", raising=False)
    monkeypatch.delenv("DATABASE_PATH", raising=False)

    settings = Settings(_env_file=None)

    assert settings.app_name == "nuevo-proyecto"
    assert settings.debug is False
    assert settings.database_path == "productos.db"


def test_lee_variables_de_entorno(monkeypatch):
    monkeypatch.setenv("APP_NAME", "mi-app")
    monkeypatch.setenv("DEBUG", "true")
    monkeypatch.setenv("DATABASE_PATH", "otra.db")

    settings = Settings(_env_file=None)

    assert settings.app_name == "mi-app"
    assert settings.debug is True
    assert settings.database_path == "otra.db"


def test_debug_no_booleano_cuenta_como_false(monkeypatch):
    monkeypatch.setenv("DEBUG", "release")

    settings = Settings(_env_file=None)

    assert settings.debug is False
