# formacion-petroecuador

Proyecto de práctica para la formación en desarrollo con agentes de código y OpenSpec.

Proyecto pequeño. La prioridad es **funcionar pronto y ser fácil de cambiar**, no ser elegante ni escalar.

## Stack

- Python 3.12+ gestionado con **uv**
- **FastAPI** para la API, **Pydantic** para datos y configuración
- **Jinja2 + HTMX + Pico.css** (sin clases) para las páginas, servidas por la misma app: sin npm ni build
- **pytest** para tests, **ruff** para lint y formato
- **Docker** para desplegar

## Comandos

| Para | Comando |
|---|---|
| Instalar dependencias | `uv sync` |
| Arrancar en local | `uv run python -m uvicorn app.main:app --reload` y abre http://localhost:8000 |
| Comprobar (lint con reglas de seguridad + formato + tests) | `uv run ruff check . && uv run ruff format --check . && uv run python -m pytest` |
| Ver cobertura (unitarios, integración y total) | `uv run python scripts/cobertura.py` |
| Auditar dependencias (vulnerabilidades conocidas) | `uv run --with pip-audit python -m pip_audit` |
| Formatear | `uv run ruff format . && uv run ruff check --fix .` |
| Añadir dependencia | `uv add <paquete>` (dev: `uv add --dev <paquete>`) |

## Estructura

```
app/
  main.py      # crea la app FastAPI y registra routers
  config.py    # configuración desde .env
  web.py       # plantillas Jinja2 y página de inicio
  <feature>.py # una funcionalidad = un fichero (lógica + API + páginas)
  templates/
    base.html  # plantilla común: todas las páginas la extienden
    <feature>/ # páginas de cada funcionalidad
  static/      # htmx y Pico.css vendorizados (ver LICENCIAS.md)
tests/
  unit/        # lógica y funciones sueltas, sin levantar la app ni la BD
  integration/ # a través de la API (TestClient) y/o con BD real (SQLite)
scripts/
  cobertura.py # informe de cobertura por consola
openspec/      # specs y cambios (OpenSpec)
.claude/
  settings.json # permisos del agente (Claude Code)
```

Los tests se nombran `test_<feature>.py` dentro de la carpeta que corresponda.

Cuando un fichero de funcionalidad pase de ~300 líneas, conviértelo en un paquete `app/<feature>/`. No antes.

## Frontal

- Páginas HTML servidas por la propia app con Jinja2. Nada de npm, build ni frameworks JavaScript.
- URLs: la API en `/api/<feature>`; las páginas en `/<feature>` (listado) y `/<feature>/nuevo` (alta).
- Plantillas en `app/templates/<feature>/`; todas extienden `base.html`. Cada funcionalidad añade su enlace al menú.
- Estilos: Pico.css sin clases. Usa HTML semántico (`table`, `form`, `label`, `article`, `nav`) y no escribas CSS salvo que la spec lo pida.
- HTMX solo para actualizar una parte de la página (un filtro que refresca la tabla). Los formularios funcionan también sin JavaScript.
- La página y la API usan la misma función de lógica: nunca dupliques una validación en la página.
- Formulario con errores: se vuelve a mostrar con lo que escribió el usuario, el mensaje junto a cada campo y `aria-invalid="true"` en el campo (Pico lo marca en rojo). Estado 422.
- Alta correcta: redirección 303 al listado (Post/Redirect/Get).
- Tests de páginas en `tests/integration/`: comprueban el estado y que el HTML contiene lo esperado.

## Flujo de trabajo

Todo cambio funcional pasa por OpenSpec en tres pasos:

1. `/openspec-propose "<idea>"` → propuesta, specs y tareas. **Espera a que el humano la revise.**
2. `/openspec-apply-change` → implementa las tareas una a una.
3. `/openspec-archive-change` → cierra el cambio y actualiza las specs.

Correcciones triviales (erratas, renombrados, ajustes de estilo) se pueden hacer directamente, sin OpenSpec.

## Reglas de simplicidad

- Haz lo mínimo que cumple la spec. Nada "por si acaso".
- No añadas capas (repositorios, servicios, interfaces, factorías) si no hay al menos dos usos reales.
- No añadas dependencias sin justificarlo en la propuesta. Antes, mira si la librería estándar o lo que ya está instalado basta.
- Base de datos: empieza con SQLite. Cambia solo si la spec lo pide.
- Código explícito antes que mágico. Nombres claros antes que comentarios.

## Terminado significa

- El comando **Comprobar** pasa sin errores.
- Cada funcionalidad nueva tiene tests unitarios de su lógica y al menos un test de integración por endpoint y por página (caso feliz y caso de error).
- `uv run python scripts/cobertura.py` termina sin error (cobertura total ≥ 80 %).
- Si el cambio añade o actualiza dependencias, **Auditar dependencias** no encuentra vulnerabilidades. Si encuentra alguna, para y avisa al humano.
- La tarea está marcada en `tasks.md`.

## Nunca

- Commitear `.env`, claves o tokens. Los secretos van en `.env`; las variables nuevas se documentan en `.env.example`.
- Leer, crear, copiar o editar `.env`. Lo crea y lo mantiene el humano: si hace falta una variable nueva, documéntala en `.env.example` y pídele que la añada.
- Editar `uv.lock` a mano.
- Desactivar o saltarse tests o reglas de ruff para que algo pase. Un `# noqa: S…` solo con un comentario que explique por qué es seguro.
- Construir SQL concatenando texto. Siempre consultas con parámetros.
- Devolver trazas internas, rutas o SQL en las respuestas de error.
- Modificar `.claude/` o `.codex/` (los permisos del agente) sin que lo pida el humano.
- Usar `|safe` o `Markup` con datos que vengan del usuario.
- Cargar JavaScript o CSS desde un CDN: se vendorizan en `app/static`.

## Seguridad

- **Lint:** las reglas `S` de ruff (seguridad) se ejecutan en cada **Comprobar**.
- **Dependencias:** cada dependencia nueva se justifica en la propuesta, se instala con permiso del humano y pasa la auditoría. Desconfía de nombres parecidos a paquetes conocidos.
- **Permisos del agente:** impiden leer o editar `.env`, borrar en masa y usar `sudo`, y piden permiso para instalar paquetes, hacer `git push` o salir a internet.
  - Claude Code: `.claude/settings.json` y el hook `.claude/hooks/proteger_env.py`, que bloquea cualquier herramienta o comando que mencione un `.env` (salvo `.env.example`). Tests en `tests/unit/test_proteger_env.py`.
  - Codex: `.codex/config.toml` (sandbox que deniega los `.env` a nivel de sistema) y `.codex/rules/proyecto.rules`. Solo se aplican si el proyecto es de confianza.
    - **uv y openspec dentro del sandbox de Codex:** el sandbox solo deja escribir en el proyecto y no tiene red. Por eso `uv sync`, `uv run` y `openspec` pueden fallar con "acceso denegado" (escriben en su caché, sus Pythons o su configuración, fuera del proyecto) o con errores de conexión. Si pasa, vuelve a lanzar el mismo comando pidiendo aprobación para ejecutarlo fuera del sandbox, y explica al humano por qué. No cambies `UV_CACHE_DIR`, no muevas la caché al proyecto, no uses `--offline` y no edites `.codex/` para esquivarlo.
  - Con otra herramienta de código, configura un equivalente.
  - Si un bloqueo te impide avanzar, no lo rodees: para y pregunta al humano.
- **Contenedor:** la imagen se ejecuta con un usuario sin privilegios, nunca como root.
- **XSS:** Jinja2 escapa el HTML por defecto; no lo desactives.

## Antes de producción

- [ ] Secretos solo en variables de entorno
- [ ] Autenticación en los endpoints y páginas que no sean públicos
- [ ] Protección CSRF en los formularios si hay sesión o autenticación
- [ ] Errores devuelven mensajes claros, sin trazas internas
- [ ] Logs de las operaciones importantes
- [ ] Tests de los flujos principales en verde
- [ ] Auditoría de dependencias sin vulnerabilidades
- [ ] La imagen Docker construye y arranca sin root (`docker build -t app . && docker run -p 8000:8000 --env-file .env app`)
- [ ] Revisión humana del código
