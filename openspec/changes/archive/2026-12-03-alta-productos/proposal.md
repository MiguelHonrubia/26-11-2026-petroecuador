# Proposal

## Why

El área comercial ya consulta el catálogo (PRD-101), pero no puede añadir productos nuevos. El ticket PRD-102 pide darlos de alta por API y desde un formulario web, y que aparezcan en el listado en su posición por código.

## What Changes

- `POST /api/productos`: da de alta un producto y devuelve `201` con `activo = true`. Responde `409` si el código está duplicado y `422` si hay errores de validación, con el formato de error de PRD-101.
- Reglas del alta:
  - Todos los campos son obligatorios.
  - El código sigue el formato `AAA-000` y es único.
  - El nombre tiene entre 1 y 100 caracteres.
  - El tipo y la unidad son de su catálogo.
  - Regla de negocio: el `GLP` solo se mide en `KG`; el resto de tipos, en `GALON` o `BARRIL`.
- Una única función de alta y una única traducción de errores, compartidas por la API y el formulario.
- Página `/productos/nuevo`:
  - Formulario con código, nombre y los desplegables de tipo y unidad.
  - Si el alta es correcta, redirige con 303 a `/productos?nuevo=<codigo>`.
  - Si hay errores, vuelve a mostrar el formulario con estado 422, lo que escribió el usuario y el error junto a cada campo.
- `/productos`:
  - Botón «Nuevo producto».
  - La fila del producto recién creado aparece resaltada.

Sin dependencias nuevas.

## Capabilities

### New Capabilities

(ninguna)

### Modified Capabilities

- `productos`: añade el alta por API y por formulario con sus reglas de validación, el botón «Nuevo producto» en el listado y el resaltado del producto recién creado.

## Impact

- `app/productos.py`: modelo de entrada, regla tipo/unidad, función de alta, endpoint `POST` y páginas del formulario.
- `app/main.py`: la traducción de errores pasa a un fichero compartido (`app/errores.py`) y se añade el error 409.
- Plantillas: `productos/nuevo.html` nueva; `listado.html` y `_tabla.html` cambian.
- Tests unitarios e integración de `productos`.

## Fuera de alcance

Edición, borrado, autenticación y paginación.
