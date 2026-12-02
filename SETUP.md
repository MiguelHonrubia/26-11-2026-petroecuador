# SETUP — Montar un proyecto nuevo a partir de esta plantilla

> **Para el agente:** este fichero son instrucciones para ti. Ejecútalas en orden, de principio a fin.
> Explica en una línea qué haces en cada paso. Si un paso falla, para, explica el error y propón cómo arreglarlo antes de seguir.
> No instales nada en el sistema (fuera de este proyecto) sin pedir permiso antes.
> **No leas, crees, copies ni edites ningún `.env`**, ni siquiera durante el setup. Los permisos del agente lo bloquean a propósito: no intentes rodearlo. El `.env` lo crea el usuario a mano al final (paso 8). La app y los tests funcionan sin él.

### Si eres Codex: comandos que necesitan salir del sandbox

El sandbox de Codex solo deja escribir dentro del proyecto y no tiene red. Varios comandos del setup escriben fuera o descargan cosas, así que **dentro del sandbox fallan** con "acceso denegado", "permission denied" o errores de conexión:

| Comando | Por qué falla dentro del sandbox |
|---|---|
| `uv sync`, `uv run …` | uv escribe en su caché y en sus Pythons (fuera del proyecto) y descarga paquetes y Python |
| `openspec …` | escribe su configuración global en la carpeta del usuario y puede consultar internet |
| `npm install -g …` | instala fuera del proyecto y descarga de internet |

Lanza estos comandos **desde el principio pidiendo aprobación para ejecutarlos fuera del sandbox** (no esperes a que fallen) y explica al usuario en una línea por qué. Si el usuario lo rechaza, para y pídele que los ejecute él en su terminal.

No lo rodees: no cambies `UV_CACHE_DIR`, no muevas cachés al proyecto, no uses `--offline` y no edites `.codex/`.

Antes de empezar, comprueba con el usuario:

1. **Trust:** el proyecto está marcado como de confianza. Si no, Codex no carga `.codex/config.toml` ni `.codex/rules/` y el sandbox usa otros valores.
2. **Windows:** el perfil de `.codex/config.toml` niega los `.env`, y eso solo funciona con el sandbox `elevated` (o `mxc`). Con `unelevated` el sandbox no admite rutas denegadas y los comandos fallan con "acceso denegado". Si Codex avisa de ello, el usuario debe poner en su `~/.codex/config.toml` (no en el del proyecto):

   ```toml
   [windows]
   sandbox = "elevated"
   ```

3. **En Windows usa `openspec.cmd`**, no `openspec`: en PowerShell `openspec` resuelve a `openspec.ps1`, que la política de ejecución suele bloquear. `openspec.cmd` es el mismo programa y no necesita cambiar nada del sistema.

| Error | Causa | Qué hacer |
|---|---|---|
| "Acceso denegado" / "permission denied" en `uv sync`, `uv run`, `openspec`, `npm` | El comando escribe fuera del proyecto o usa la red | Repetirlo pidiendo aprobación para salir del sandbox |
| Errores de conexión al descargar paquetes o Python | El sandbox no tiene red | Igual: repetir fuera del sandbox |
| `openspec.ps1` no está firmado / "la ejecución de scripts está deshabilitada" | Política de ejecución de PowerShell | Usar `openspec.cmd`. No pidas `Set-ExecutionPolicy` |
| Aviso de que el sandbox no admite rutas denegadas | Windows con sandbox `unelevated` | El usuario configura `[windows] sandbox = "elevated"` en `~/.codex/config.toml` (punto 2) |
| "Una directiva de Control de aplicaciones bloqueó este archivo" | Windows bloquea los `.exe` de `.venv\Scripts` | Usar `python -m` (ya está así en los comandos) |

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
- **Windows:** usa `openspec.cmd --version` (y `openspec.cmd` en el paso 5). En PowerShell, `openspec` resuelve a `openspec.ps1`, que la política de ejecución suele bloquear; `openspec.cmd` es el mismo programa. No pidas al usuario cambiar `Set-ExecutionPolicy`.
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
```

`uv sync` crea `.venv/`, instala Python si hace falta y genera `uv.lock`. En Codex, ejecútalo fuera del sandbox (ver arriba).

**No crees el `.env`.** Lo hará el usuario al final (paso 8). Hasta entonces la app usa los valores por defecto de `app/config.py`.

## Paso 5 — Activar OpenSpec

`openspec/config.yaml` ya viene configurado (idioma, contexto y reglas de simplicidad). **No lo sobrescribas.**

En Codex, ejecuta los comandos de `openspec` de este paso fuera del sandbox (ver arriba).

Ejecuta `openspec init` con el id de la herramienta que estás usando tú, más las que haya indicado el usuario en el paso 1, separadas por comas:

```bash
# macOS / Linux
openspec init --tools <ids> --profile core --scope project --no-animation --no-copilot-cloud
```

```powershell
# Windows
openspec.cmd init --tools <ids> --profile core --scope project --no-animation --no-copilot-cloud
```

En Windows, usa también `openspec.cmd` en las comprobaciones de abajo (`openspec.cmd list --json`).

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
| Codex | `.codex/config.toml` + `.codex/rules/proyecto.rules` | Codex solo los carga si el proyecto es de confianza: pide al usuario que acepte *trust* al abrirlo. En Windows necesita el sandbox `elevated` (ver "Si eres Codex" al principio). Comprueba las reglas con `codex execpolicy check --pretty --rules .codex/rules/proyecto.rules -- git push origin main` (debe decir `prompt`). |
| Otras | — | Avisa al usuario de que debe configurar permisos equivalentes en su herramienta (no leer `.env`, pedir permiso antes de instalar paquetes o hacer `git push`). |

Borra la carpeta de la herramienta que el equipo no use (`.claude/` o `.codex/`) solo si el usuario lo confirma.

## Paso 6 — Verificar que todo funciona

```bash
uv run ruff check .
uv run ruff format --check .
uv run python -m pytest
```

Los tres deben pasar. Se usa `python -m` (también con uvicorn y pip-audit) porque en Windows con Control de aplicaciones los `.exe` que crea uv en `.venv\Scripts` pueden estar bloqueados ("Una directiva de Control de aplicaciones bloqueó este archivo"). Ejecuta también el informe de cobertura y la auditoría de dependencias, y comprueba que terminan sin error:

```bash
uv run python scripts/cobertura.py
uv run --with pip-audit python -m pip_audit
```

Si la auditoría encuentra vulnerabilidades, no sigas: enséñaselas al usuario y pregúntale.

Después arranca la app un momento y comprueba el endpoint de salud:

```bash
uv run python -m uvicorn app.main:app --port 8000
# en otra terminal: GET http://localhost:8000/health → {"status": "ok"}
#                   GET http://localhost:8000/        → página de inicio (sin .env muestra el nombre por defecto)
```

Para el servidor cuando termines.

## Paso 7 — Primer commit

```bash
git init
git add -A
git commit -m "chore: setup inicial desde plantilla de capa agéntica"
```

`.gitignore` ya excluye `.env`: cuando el usuario lo cree, no se subirá al repositorio.

## Paso 8 — Cerrar el setup

1. Borra este fichero (`SETUP.md`): el setup es de un solo uso. La plantilla original no se toca.
2. Haz commit: `git commit -am "chore: eliminar SETUP.md"`.
3. Muestra al usuario un resumen corto:
   - Qué se ha instalado y con qué versiones (Python, uv, OpenSpec).
   - Cómo arrancar la app.
   - **Lo que tiene que hacer él a mano.** Copia este bloque tal cual:

     > **Crea tu fichero de configuración local.** El agente no puede tocarlo porque ahí irán los secretos.
     >
     > 1. En la carpeta del proyecto, copia `.env.example` a `.env`:
     >    - PowerShell: `Copy-Item .env.example .env`
     >    - macOS, Linux o Git Bash: `cp .env.example .env`
     >    - O en el explorador de archivos: duplica `.env.example` y renombra la copia a `.env`.
     > 2. Abre `.env` con tu editor y revisa los valores (`APP_NAME` es el título que se ve en las páginas).
     > 3. Reinicia la app si estaba arrancada.
     > 4. Si más adelante una funcionalidad necesita una variable nueva, el agente la documentará en `.env.example` y te pedirá que la añadas tú a tu `.env`.

   - Si usa **Codex**: que abra el proyecto y acepte *trust* para que se carguen `.codex/config.toml` y `.codex/rules/`.
   - **Siguiente paso:** describir la primera funcionalidad con `/openspec-propose "<idea>"`.
