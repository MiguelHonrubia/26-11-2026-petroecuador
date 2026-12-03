# Design

## Context

PRD-101 ya tiene el modelo `Producto`, `listar_productos` y los handlers de errores en `app/main.py`. Ver proposal.md y specs/productos/spec.md.

## Goals / Non-Goals

**Goals:** una sola validación (`ProductoNuevo`) y una sola función de alta (`crear_producto`), usadas por la API y el formulario (CA-7).

**Non-Goals:** CSRF y autenticación, porque no hay sesión.

## Decisions

- **`ProductoNuevo`** (Pydantic) con los cuatro campos y un `field_validator("unidad")` para la regla tipo/unidad, así el error cae en `unidad`. Se usa `PydanticCustomError` para que el mensaje no lleve el prefijo «Value error,».
- **Duplicados:** `crear_producto` inserta y convierte el `IntegrityError` de la clave primaria en `CodigoDuplicado`. Se evita así un SELECT previo, que tendría condición de carrera. Un handler lo traduce a 409.
- **`app/errores.py`** (nuevo): `traducir_errores(errors)` convierte los errores de Pydantic en `[{campo, detalle}]`. La usan el handler de la API y el formulario, con dos usos reales. Los handlers de `main.py` se mueven aquí.
- **Formulario:** recibe los campos con `Form`, construye `ProductoNuevo` y, si hay `ValidationError` o `CodigoDuplicado`, vuelve a pintar el formulario con `traducir_errores` y estado 422. Si el alta es correcta, responde 303.
- **Resaltado:** `?nuevo=` se pasa a `_tabla.html`, que envuelve las celdas de esa fila en `<mark>`.

## Risks / Trade-offs

- [El JSON mal formado da un error con `campo` `body`] → Es aceptable: sigue el formato común.
