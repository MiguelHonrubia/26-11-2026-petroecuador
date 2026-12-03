# formacion-petroecuador

Proyecto de práctica para la formación en desarrollo con agentes de código y OpenSpec.

## Cómo arrancar

1. Instala las dependencias: `uv sync`
2. Crea tu `.env` copiando `.env.example` (PowerShell: `Copy-Item .env.example .env`; macOS/Linux: `cp .env.example .env`) y revisa los valores.
3. Arranca la app: `uv run python -m uvicorn app.main:app --reload` y abre http://localhost:8000

| Para | Comando |
|---|---|
| Comprobar (lint + formato + tests) | `uv run ruff check . && uv run ruff format --check . && uv run python -m pytest` |
| Ver cobertura | `uv run python scripts/cobertura.py` |
| Auditar dependencias | `uv run --with pip-audit python -m pip_audit` |
| Formatear | `uv run ruff format . && uv run ruff check --fix .` |

## Desarrollo

Todo cambio funcional pasa por OpenSpec:

- `/openspec-propose "<idea>"` → revisa la propuesta
- `/openspec-apply-change` → el agente implementa
- `/openspec-archive-change` → cierras el cambio

Las reglas del proyecto están en `AGENTS.md`.
