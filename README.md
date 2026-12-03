# petroecuador-productos

Consulta y alta del catálogo de productos combustibles para el área comercial.

## Cómo arrancar

| Para | Comando |
|---|---|
| Instalar dependencias | `uv sync` |
| Arrancar en local | `uv run python -m uvicorn app.main:app --reload` y abre http://localhost:8000 |
| Comprobar (lint + formato + tests) | `uv run ruff check . && uv run ruff format --check . && uv run python -m pytest` |
| Ver cobertura | `uv run python scripts/cobertura.py` |
| Auditar dependencias | `uv run --with pip-audit python -m pip_audit` |
| Formatear | `uv run ruff format . && uv run ruff check --fix .` |

La configuración local va en `.env` (copia `.env.example` a `.env` y revisa los valores). Sin `.env` la app usa los valores por defecto.

Para desarrollar, sigue el flujo de OpenSpec descrito en `AGENTS.md`.
