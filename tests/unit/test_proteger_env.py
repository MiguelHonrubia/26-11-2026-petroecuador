"""Tests del hook que impide al agente (Claude Code) leer o tocar ficheros .env."""

import importlib.util
from pathlib import Path

import pytest

RUTA_HOOK = Path(__file__).resolve().parents[2] / ".claude" / "hooks" / "proteger_env.py"
_spec = importlib.util.spec_from_file_location("proteger_env", RUTA_HOOK)
proteger_env = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(proteger_env)
motivo_bloqueo = proteger_env.motivo_bloqueo


@pytest.mark.parametrize(
    "comando",
    [
        "cat .env",
        "head -5 .env",
        "type .env",
        "Get-Content .env",
        "Get-Content ./.env",
        "python -c \"print(open('.env').read())\"",
        "grep SECRET .env.local",
        "cat config/.env.production",
        "less .\\.env",
        "cp .env /tmp/x",
        # Ni siquiera crearlo desde la plantilla: el .env lo crea el humano.
        "cp .env.example .env",
        "Copy-Item .env.example .env",
    ],
)
def test_bloquea_comandos_que_tocan_env(comando):
    assert motivo_bloqueo("Bash", {"command": comando}) is not None
    assert motivo_bloqueo("PowerShell", {"command": comando}) is not None


@pytest.mark.parametrize(
    "comando",
    [
        "cat .env.example",
        "uv run pytest",
        "ls .venv",
        "cat .envrc",
        "grep -n templates.env app/web.py",
    ],
)
def test_permite_comandos_sin_env(comando):
    assert motivo_bloqueo("Bash", {"command": comando}) is None


@pytest.mark.parametrize(
    ("herramienta", "entrada"),
    [
        ("Read", {"file_path": "C:\\proyecto\\.env"}),
        ("Read", {"file_path": "/proyecto/.env.local"}),
        ("Edit", {"file_path": ".env", "old_string": "a", "new_string": "b"}),
        ("Write", {"file_path": "./.env", "content": "X=1"}),
        ("Grep", {"pattern": "SECRET", "path": ".env"}),
        ("Grep", {"pattern": "SECRET", "glob": "**/.env*"}),
    ],
)
def test_bloquea_rutas_env(herramienta, entrada):
    assert motivo_bloqueo(herramienta, entrada) is not None


@pytest.mark.parametrize(
    ("herramienta", "entrada"),
    [
        ("Read", {"file_path": "/proyecto/.env.example"}),
        ("Read", {"file_path": "/proyecto/app/config.py"}),
        # Editar un fichero que menciona ".env" en su contenido está permitido.
        ("Edit", {"file_path": "app/config.py", "old_string": '".env"', "new_string": '".env"'}),
        # Buscar el texto ".env" dentro del código está permitido.
        ("Grep", {"pattern": r"\.env", "path": "app"}),
    ],
)
def test_permite_rutas_sin_env(herramienta, entrada):
    assert motivo_bloqueo(herramienta, entrada) is None
