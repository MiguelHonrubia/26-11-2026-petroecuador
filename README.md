# Plantilla de capa agéntica — RocketIA

Plantilla para arrancar proyectos pequeños en Python, con API y páginas web (prototipos o primeras versiones para producción) desarrollándolos con un agente de código y OpenSpec.

## Cómo empezar un proyecto nuevo

1. **Copia** esta carpeta con el nombre del proyecto nuevo (no trabajes sobre la plantilla).
2. **Abre** la copia con tu agente de código (Claude Code, Codex, Copilot, Cursor…).
   En Codex, acepta *trust* al abrir el proyecto y aprueba cuando pida ejecutar `uv`, `npm` u `openspec` fuera del sandbox: necesitan red y escribir fuera del proyecto.
3. **Pídele:** `Lee SETUP.md y ejecútalo paso a paso.`
   Te preguntará el nombre y la descripción, instalará todo, verificará que funciona y hará el primer commit.
4. **Crea tú el `.env`** cuando el agente termine: copia `.env.example` a `.env` (PowerShell: `Copy-Item .env.example .env`; macOS/Linux: `cp .env.example .env`) y revisa los valores. El agente no puede leer ni crear este fichero, por seguridad.
5. **Desarrolla** con el flujo de OpenSpec:
   - `/openspec-propose "<idea>"` → revisa la propuesta
   - `/openspec-apply-change` → el agente implementa
   - `/openspec-archive-change` → cierras el cambio

> En Cursor y Copilot el comando puede aparecer con otro prefijo; busca "openspec" en el menú de comandos `/`.

## Requisitos

- git
- [uv](https://docs.astral.sh/uv/)
- Node.js 20.19 o superior (solo para OpenSpec)
- Docker (opcional, para desplegar)

## Qué contiene

| Fichero | Para qué |
|---|---|
| `SETUP.md` | Instrucciones de montaje que ejecuta el agente (se borra al terminar) |
| `AGENTS.md` | Reglas del proyecto que lee el agente en cada sesión |
| `CLAUDE.md` | Apunta a `AGENTS.md` para Claude Code |
| `.claude/settings.json`, `.claude/hooks/` | Permisos de Claude Code: no leer `.env` (con un hook que lo bloquea en cualquier comando), pedir permiso antes de instalar o hacer `git push` |
| `.codex/config.toml`, `.codex/rules/` | Lo mismo para Codex: sandbox que deniega los `.env` y reglas de comandos (requiere marcar el proyecto como de confianza) |
| `openspec/config.yaml` | Idioma y reglas de simplicidad para las propuestas |
| `app/`, `tests/` | Esqueleto mínimo de FastAPI con `/health` y una página de inicio; tests separados en `unit/` e `integration/` |
| `app/templates/`, `app/static/` | Frontal sin build: plantillas Jinja2, HTMX y Pico.css vendorizados |
| `scripts/cobertura.py` | Informe de cobertura por consola: unitarios, integración y total |
| `pyproject.toml` | Dependencias y configuración de ruff (con reglas de seguridad) y pytest |
| `Dockerfile` | Imagen para desplegar, con usuario sin privilegios |
