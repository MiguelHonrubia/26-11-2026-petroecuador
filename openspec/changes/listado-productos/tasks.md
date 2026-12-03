# Tasks

## 1. Datos

- [x] 1.1 Añadir `database_path` a `app/config.py` y documentar `DATABASE_PATH` en `.env.example`; verificar con un test en `tests/unit/test_config.py`
- [x] 1.2 Crear `app/productos.py` con los `StrEnum` `Tipo` y `Unidad`, el modelo `Producto`, la creación de la tabla y la semilla idempotente en el `lifespan`; verificar con tests de integración de semilla (tres productos; arrancar dos veces no duplica, CA-5)
- [x] 1.3 Implementar `listar_productos(tipo)` ordenada por `codigo` con consulta parametrizada; verificar con tests de integración (sin filtro, DIESEL, JET_FUEL vacío) sobre una BD en `tmp_path` (usan BD, así que van en `tests/integration`, según AGENTS.md); validaciones del modelo en `tests/unit`

## 2. API

- [x] 2.1 Añadir manejadores de error para `/api/` (validación → `422 VALIDACION`, inesperado → `500 ERROR_INTERNO`) en `app/main.py`; verificar con tests de integración que el formato es `{codigo, mensaje, errores}` y no contiene trazas ni SQL (CA-6)
- [x] 2.2 Añadir `GET /api/productos?tipo=` y registrar el router; verificar con tests de integración CA-1, CA-2, CA-3 y CA-4

## 3. Página

- [x] 3.1 Crear `app/templates/productos/listado.html` y el parcial `_tabla.html`, la ruta `/productos` (página completa o parcial si llega `HX-Request`) y el enlace «Productos» en `base.html`; verificar con tests de integración CA-7, CA-8 (sin JS, con `HX-Request`, sin coincidencias), tipo inválido (422) y enlace en el menú
- [x] 3.2 Comprobar a mano en `uv run python -m uvicorn app.main:app --reload` que el desplegable refresca la tabla sin recargar la página

## 4. Cierre

- [x] 4.1 Ejecutar Comprobar (`uv run ruff check . && uv run ruff format --check . && uv run python -m pytest`) y `uv run python scripts/cobertura.py` (≥ 80 %); sin dependencias nuevas, no hace falta Auditar

## Workflow follow-up

- Pedir al humano que añada `DATABASE_PATH` a su `.env` si quiere otra ruta distinta de la por defecto.
- Archivar el cambio con `/openspec-archive-change` tras la revisión.
