import pytest

from app.config import settings


@pytest.fixture(autouse=True)
def bd_temporal(tmp_path, monkeypatch):
    """Cada test usa su propia base de datos SQLite: nunca la de desarrollo."""
    monkeypatch.setattr(settings, "db_path", str(tmp_path / "test.db"))
