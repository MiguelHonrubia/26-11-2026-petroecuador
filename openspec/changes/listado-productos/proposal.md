# Proposal

## Why

El área comercial necesita consultar el catálogo de productos combustibles (qué productos hay y en qué unidad se miden) y hoy la app no tiene ninguna funcionalidad. Es la primera pieza (ticket PRD-101); el alta llegará en PRD-102.

## What Changes

- Tabla `productos` en SQLite con `codigo`, `nombre`, `tipo`, `unidad` y `activo`.
- Semilla idempotente al arrancar: si la tabla está vacía se cargan `GAS-001`, `DSL-001` y `GLP-001`.
- API `GET /api/productos?tipo=<tipo>`: lista ordenada por `codigo`, filtro opcional por tipo; `422` si el tipo no es del catálogo.
- Formato de error común de la API: `{codigo, mensaje, errores[]}`, sin trazas ni SQL.
- Página `/productos`: título «Productos combustibles», desplegable de tipo que refresca la tabla con HTMX (y funciona sin JavaScript con `?tipo=`), mensaje «No hay productos de este tipo» si no hay resultados y enlace «Productos» en el menú.
- API y página usan la misma función de consulta.

Sin dependencias nuevas: `sqlite3` es de la librería estándar.

## Capabilities

### New Capabilities

- `productos`: catálogo de productos combustibles: modelo, semilla, consulta por API y página de listado con filtro por tipo.

### Modified Capabilities

(ninguna)

## Impact

- Nuevo `app/productos.py` (lógica, API y páginas) y plantillas en `app/templates/productos/`.
- `app/main.py`: registra el router e inicializa la BD y la semilla al arrancar.
- `app/config.py`: ruta del fichero SQLite (variable documentada en `.env.example`).
- `app/templates/base.html`: enlace «Productos» en el menú.
- Tests nuevos en `tests/unit/` y `tests/integration/`.

## Fuera de alcance

Alta, edición, borrado, autenticación y paginación.
