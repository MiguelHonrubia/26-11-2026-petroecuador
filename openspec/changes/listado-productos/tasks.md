# Tasks

## 1. Datos

- [ ] 1.1 Añadir `db_path` a `app/config.py` (por defecto `productos.db`) y documentar `DB_PATH` en `.env.example`. Se verifica con un test en `tests/unit/test_config.py`.
- [ ] 1.2 Crear `app/productos.py` con los enums `Tipo` y `Unidad`, la creación de la tabla y la semilla idempotente. Se ejecutan en el `lifespan` de `app/main.py`. Se verifica con `tests/integration/test_productos.py` sobre una BD temporal: con la tabla vacía se cargan 3 productos y al arrancar dos veces siguen siendo 3.
- [ ] 1.3 Implementar `listar_productos(tipo)` con una consulta con parámetros, ordenada por `codigo`. Se verifica con tests de integración contra SQLite (sin filtro, con `DIESEL` y con `JET_FUEL`, que devuelve vacío).

## 2. API

- [ ] 2.1 Añadir `GET /api/productos?tipo=` al router y registrarlo en `app/main.py`. Se verifica con tests de integración de CA-1, CA-2 y CA-4.
- [ ] 2.2 Añadir los handlers de errores de la API con el formato `{codigo, mensaje, errores[]}`, sin trazas. Se verifica con tests de CA-3 (422 en el campo `tipo`, cuerpo exacto) y de un error interno simulado (500 sin traza ni SQL).

## 3. Página

- [ ] 3.1 Crear la página `/productos` (`app/templates/productos/listado.html` y el fragmento `_tabla.html`) con título, desplegable, tabla y el mensaje «No hay productos de este tipo». Añadir el enlace «Productos» en `base.html`. Se verifica con tests de integración de CA-7, `?tipo=DIESEL`, `?tipo=JET_FUEL` y el enlace del menú.
- [ ] 3.2 Añadir el filtro con HTMX (`hx-get` y `hx-target`; con `HX-Request` se devuelve solo el fragmento) y 422 con un mensaje legible si el tipo no es válido. Se verifica con tests de integración (con la cabecera `HX-Request` llega solo la tabla; con `?tipo=CARBON` llega un 422) y probándolo a mano en el navegador.

## 4. Cierre

- [ ] 4.1 Ejecutar **Comprobar** (`uv run ruff check . && uv run ruff format --check . && uv run python -m pytest`) y `uv run python scripts/cobertura.py` (total ≥ 80 %). No hay dependencias nuevas, así que no hace falta auditar.

## Workflow follow-up

- Archivar el cambio con `/openspec-archive-change` tras la revisión humana.
