# Tasks

## 1. Lógica del alta

- [x] 1.1 Añadir `ProductoNuevo` en `app/productos.py` con la regla tipo/unidad en `unidad` (`PydanticCustomError`). Se verifica con tests unitarios en `tests/unit/test_productos.py`: formato de código (CA-2), nombre (CA-5), catálogos (CA-4), GLP solo en KG y líquidos solo en GALON o BARRIL (CA-6).
- [x] 1.2 Añadir `crear_producto(nuevo)`, que guarda con `activo = true`, y la excepción `CodigoDuplicado` a partir del `IntegrityError`. Se verifica con tests de integración contra SQLite: el alta aparece en `listar_productos` y un duplicado lanza `CodigoDuplicado` sin cambiar el listado.

## 2. API

- [x] 2.1 Mover los handlers de errores de `app/main.py` a `app/errores.py`, con `traducir_errores(errors)`, y añadir el handler de `CodigoDuplicado` (409, campo `codigo`). Se verifica porque los tests de errores de PRD-101 siguen en verde.
- [x] 2.2 Añadir `POST /api/productos` (201). Se verifica con tests de integración de CA-1 a CA-6: 201 con `activo = true` y posición en el listado, 422 por campo y 409 con el listado sin cambios.

## 3. Páginas

- [x] 3.1 Crear `GET /productos/nuevo` y la plantilla `productos/nuevo.html` (código, nombre y los desplegables de tipo y unidad), y el botón «Nuevo producto» en `listado.html`. Se verifica con tests de integración: el formulario devuelve 200 con sus campos y el listado tiene el botón.
- [x] 3.2 Crear `POST /productos/nuevo` con `ProductoNuevo`, `crear_producto` y `traducir_errores`. Si el alta es correcta, responde 303 a `/productos?nuevo=<codigo>`. Si no, devuelve 422 con los valores, el mensaje junto al campo y `aria-invalid="true"`. Se verifica con tests de integración de CA-8 (duplicado y GLP en GALON) y CA-9 (redirección).
- [x] 3.3 Resaltar con `<mark>` la fila de `?nuevo=<codigo>` en `_tabla.html`. Se verifica con un test de integración (cuatro productos y `DSL-002` dentro de `<mark>`) y probándolo a mano en el navegador.

## 4. Cierre

- [x] 4.1 Ejecutar **Comprobar** (`uv run ruff check . && uv run ruff format --check . && uv run python -m pytest`) y `uv run python scripts/cobertura.py` (total ≥ 80 %). No hay dependencias nuevas, así que no hace falta auditar.

## Workflow follow-up

- Archivar el cambio con `/openspec-archive-change` tras la revisión humana.
