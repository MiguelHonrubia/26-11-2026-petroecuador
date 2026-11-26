# aduanas

Proyecto de formación de aduanas.

## Cómo arrancar

| Para | Comando |
|---|---|
| Instalar dependencias | `uv sync` |
| Arrancar en local | `uv run python -m uvicorn app.main:app --reload` y abre http://localhost:8000 |
| Comprobar (lint + formato + tests) | `uv run ruff check . && uv run ruff format --check . && uv run pytest` |
| Ver cobertura | `uv run python scripts/cobertura.py` |
| Auditar dependencias | `uv run --with pip-audit python -m pip_audit` |
| Formatear | `uv run ruff format . && uv run ruff check --fix .` |

La configuración local va en un fichero de entorno creado a partir de `.env.example`.
Las reglas del proyecto y el flujo de trabajo (OpenSpec) están en `AGENTS.md`.
