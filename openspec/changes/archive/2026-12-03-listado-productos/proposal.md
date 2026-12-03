# Proposal

## Why

El área comercial necesita consultar el catálogo de productos combustibles (qué productos hay y en qué unidad se miden). Hoy la app no tiene ni datos ni pantallas de negocio (ticket PRD-101). Es la base sobre la que llegará el alta (PRD-102).

## What Changes

- Nueva tabla de productos en SQLite (`codigo`, `nombre`, `tipo`, `unidad`, `activo`) con semilla idempotente de tres productos al arrancar.
- `GET /api/productos?tipo=<tipo>`: lista ordenada por `codigo`, filtro opcional por tipo; `422` si el tipo no es del catálogo.
- Formato de error común en la API: `{codigo, mensaje, errores[]}`, sin trazas ni SQL.
- Página `/productos` con título «Productos combustibles», desplegable de tipo (HTMX refresca solo la tabla; sin JS funciona con `?tipo=`), tabla código/nombre/tipo/unidad y mensaje «No hay productos de este tipo» si no hay coincidencias.
- Enlace «Productos» en el menú.
- Nueva variable de configuración para la ruta del fichero SQLite, documentada en `.env.example`.

Sin dependencias nuevas: `sqlite3` es de la librería estándar.

## Capabilities

### New Capabilities
- `productos`: catálogo de productos combustibles: modelo, semilla, consulta y filtro por tipo (API y página).
- `api-errores`: formato común y seguro de las respuestas de error de la API.

### Modified Capabilities

## Impact

- Código nuevo: `app/productos.py`, `app/templates/productos/`.
- Cambios: `app/main.py` (router, semilla al arrancar, manejador de errores), `app/config.py`, `app/templates/base.html` (menú), `.env.example`.
- Tests: `tests/unit/test_productos.py`, `tests/integration/test_productos.py`.

## Fuera de alcance

Alta, edición, borrado, autenticación y paginación. Filtrar por `activo` (el campo se guarda pero no se usa en el listado).
