# Design

## Context

PRD-101 ya tiene modelo `Producto`, tabla SQLite, listado y manejador de errores en `app/main.py`.

## Goals / Non-Goals

**Goals:** una sola validación y una sola función de alta para API y formulario.

**Non-Goals:** capa de servicios o repositorio.

## Decisions

- **`ProductoNuevo`** (Pydantic, sin `activo`) con un `field_validator("unidad")` para la regla GLP/KG: así el error cae en `unidad`. `Producto` hereda de él y añade `activo`.
- **`dar_de_alta(nuevo) -> Producto`**: `INSERT` parametrizado; `sqlite3.IntegrityError` se convierte en `ProductoDuplicado`.
- **API:** el cuerpo se declara como `ProductoNuevo`; FastAPI valida y el manejador existente da el `422`. Un manejador nuevo traduce `ProductoDuplicado` a `409 DUPLICADO`.
- **Mensajes comunes:** `app/errores.py` con `errores_por_campo(errores_pydantic)`, usado por el manejador de la API y por la página. Evita la importación circular `productos` → `main`.
- **Formulario:** `request.form()` → `ProductoNuevo.model_validate`; se capturan `ValidationError` y `ProductoDuplicado` y se pinta `nuevo.html` con 422. Sin `Form()` de FastAPI, para que un campo ausente no dé un 422 en JSON.
- **Resaltado:** `listado.html` recibe `nuevo` y `_tabla.html` envuelve el código en `<mark>`.

## Risks / Trade-offs

- [Los detalles de error cambian de inglés a español] → nadie depende aún de los textos.
