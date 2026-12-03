# Proposal

## Why

El área comercial ya consulta el catálogo (PRD-101), pero no puede añadir productos nuevos. PRD-102 pide el alta por API y desde un formulario web, con las mismas reglas en ambos.

## What Changes

- `POST /api/productos`: alta con `201` y `activo = true`; `409` si el código ya existe; `422` si los datos no son válidos.
- Regla de negocio: `GLP` solo en `KG`; el resto de tipos solo en `GALON` o `BARRIL` (error en `unidad`).
- Una única función de alta y un único modelo de entrada para API y formulario: la página no repite validaciones.
- Mensajes de detalle de error en español y comunes a API y formulario (formato, obligatorio, longitud, catálogo, duplicado).
- Página `/productos/nuevo` (GET y POST): formulario con código, nombre, tipo y unidad. Si es válido, `303` a `/productos?nuevo=<codigo>`; si no, `422` con lo escrito, el mensaje junto al campo y `aria-invalid="true"`.
- `/productos`: botón «Nuevo producto» y fila del producto recién creado resaltada con `<mark>`.

Sin dependencias nuevas (`python-multipart` ya está instalado para los formularios).

## Capabilities

### New Capabilities

### Modified Capabilities
- `productos`: se añaden el alta (API y formulario), la regla tipo/unidad, el botón «Nuevo producto» y el resaltado del producto nuevo.
- `api-errores`: se añaden el error `409` de duplicado y los mensajes de detalle en español.

## Impact

- `app/productos.py`: modelo de alta, función de alta, rutas API y de página.
- `app/main.py`: manejador del error de duplicado; los textos de detalle pasan a un sitio común con la página.
- Plantillas: nueva `app/templates/productos/nuevo.html`; cambios en `listado.html` y `_tabla.html`.
- Tests unitarios y de integración de productos.

## Fuera de alcance

Edición, borrado, autenticación y paginación. Cambiar el campo `activo` (siempre `true` al dar de alta).
