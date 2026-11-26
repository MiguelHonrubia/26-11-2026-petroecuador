# SETUP — Montar un proyecto nuevo a partir de esta plantilla

> **Para el agente:** este fichero son instrucciones para ti. Ejecútalas en orden, de principio a fin.
> Explica en una línea qué haces en cada paso. Si un paso falla, para, explica el error y propón cómo arreglarlo antes de seguir.
> No instales nada en el sistema (fuera de este proyecto) sin pedir permiso antes.

## Paso 1 — Preguntar lo mínimo

Pregunta al usuario, en un solo mensaje:

1. **Nombre del proyecto** (ej. `validador-facturas`). Conviértelo a minúsculas con guiones: es el `slug`.
2. **Descripción en una frase**: qué problema resuelve.
3. **Herramientas de código del equipo**, si usan otras además de ti (por defecto, solo tú).

No preguntes nada más. Todo lo demás ya está decidido en la plantilla.

## Paso 2 — Comprobar requisitos

Ejecuta y comprueba:

| Requisito | Comando | Mínimo |
|---|---|---|
| git | `git --version` | cualquiera |
| uv | `uv --version` | cualquiera |
| Node.js | `node --version` | 20.19 |
| OpenSpec | `openspec --version` | 2.0 |

- Si falta **uv**, propone instalarlo con el método oficial (https://docs.astral.sh/uv/getting-started/installation/) y espera confirmación. Después de instalarlo, las terminales ya abiertas pueden no encontrarlo: usa la ruta completa que indique el instalador o avisa al usuario de que abra una terminal nueva.
- Si falta **Node.js** o su versión es menor de 20.19, para y pide al usuario que lo instale.
- Si falta **OpenSpec** o su versión es menor de 2.0, propone `npm install -g @fission-ai/openspec@latest` y espera confirmación. Las versiones 1.x usan otros nombres de comandos y no coinciden con `AGENTS.md`.
- Docker es opcional: si no está, avisa de que solo hará falta para desplegar.

Python no hace falta instalarlo a mano: `uv` descarga la versión correcta en el paso 4.

## Paso 3 — Personalizar la plantilla

Sustituye los marcadores en estos ficheros:

- `pyproject.toml`: `name = "nuevo-proyecto"` → el slug; `description` → la descripción.
- `AGENTS.md`: `{{NOMBRE_PROYECTO}}` y `{{DESCRIPCION}}`.
- `README.md`: reemplaza todo el contenido por un README corto con el nombre, la descripción y la sección "Cómo arrancar" (los comandos de `AGENTS.md`).
- `.env.example`: `APP_NAME` → el nombre del proyecto (es el título que se ve en las páginas).

## Paso 4 — Instalar dependencias

```bash
uv sync
cp .env.example .env
```

`uv sync` crea `.venv/`, instala Python si hace falta y genera `uv.lock`.

La copia de `.env.example` a `.env` es la única operación sobre `.env` que permiten los permisos del agente en Claude Code. En Codex el sandbox niega escribir `.env`: pide aprobación para ejecutarla o pide al usuario que la haga él.

## Paso 5 — Activar OpenSpec

`openspec/config.yaml` ya viene configurado (idioma, contexto y reglas de simplicidad). **No lo sobrescribas.**

Ejecuta `openspec init` con el id de la herramienta que estás usando tú, más las que haya indicado el usuario en el paso 1, separadas por comas:

```bash
openspec init --tools <ids> --profile core --scope project --no-animation --no-copilot-cloud
```

| Herramienta | id |
|---|---|
| Claude Code | `claude` |
| GitHub Copilot | `github-copilot` |
| Cursor | `cursor` |
| OpenCode | `opencode` |
| Codex | `codex` |

Para cualquier otra, consulta `openspec init --help`.

Comprueba que:
- Se han creado las skills de OpenSpec (normalmente en `.agents/skills/`).
- `openspec/config.yaml` conserva el mismo `context` y las mismas `rules`. OpenSpec puede reformatear el fichero o añadir alguna clave; eso es normal.
- `openspec list --json` devuelve un `root` (no `null`).
- `.claude/settings.json`, `.claude/hooks/` y `.codex/` (los permisos del agente) siguen igual que antes.

Permisos según la herramienta:

| Herramienta | Ficheros | Qué hacer |
|---|---|---|
| Claude Code | `.claude/settings.json` + `.claude/hooks/proteger_env.py` | Nada: se cargan solos. El hook bloquea cualquier herramienta o comando que toque un `.env` (salvo `.env.example`). |
| Codex | `.codex/config.toml` + `.codex/rules/proyecto.rules` | Codex solo los carga si el proyecto es de confianza: pide al usuario que acepte *trust* al abrirlo. En Windows, el sandbox `unelevated` no admite rutas denegadas: si `codex` avisa de ello, el usuario debe configurar `[windows] sandbox = "mxc"` (o `"elevated"`) en su `~/.codex/config.toml`. Comprueba las reglas con `codex execpolicy check --pretty --rules .codex/rules/proyecto.rules -- git push origin main` (debe decir `prompt`). |
| Otras | — | Avisa al usuario de que debe configurar permisos equivalentes en su herramienta (no leer `.env`, pedir permiso antes de instalar paquetes o hacer `git push`). |

Borra la carpeta de la herramienta que el equipo no use (`.claude/` o `.codex/`) solo si el usuario lo confirma.

## Paso 6 — Verificar que todo funciona

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

Los tres deben pasar. Ejecuta también el informe de cobertura y la auditoría de dependencias, y comprueba que terminan sin error:

```bash
uv run python scripts/cobertura.py
uv run --with pip-audit pip-audit
```

Si la auditoría encuentra vulnerabilidades, no sigas: enséñaselas al usuario y pregúntale.

Después arranca la app un momento y comprueba el endpoint de salud:

```bash
uv run uvicorn app.main:app --port 8000
# en otra terminal: GET http://localhost:8000/health → {"status": "ok"}
#                   GET http://localhost:8000/        → página de inicio con el nombre del proyecto
```

Para el servidor cuando termines.

## Paso 7 — Primer commit

```bash
git init
git add -A
git commit -m "chore: setup inicial desde plantilla de capa agéntica"
```

Antes del commit, comprueba que `.env` **no** aparece en `git status` (debe estar ignorado).

## Paso 8 — Cerrar el setup

1. Borra este fichero (`SETUP.md`): el setup es de un solo uso. La plantilla original no se toca.
2. Haz commit: `git commit -am "chore: eliminar SETUP.md"`.
3. Muestra al usuario un resumen corto:
   - Qué se ha instalado y con qué versiones (Python, uv, OpenSpec).
   - Cómo arrancar la app.
   - **Siguiente paso:** describir la primera funcionalidad con `/openspec-propose "<idea>"`.
