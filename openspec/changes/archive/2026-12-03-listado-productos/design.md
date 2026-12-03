# Design

## Context

La app solo tiene la página de inicio y `/health`. No hay base de datos ni manejo de errores propio. Ver proposal.md y specs/productos/spec.md.

## Goals / Non-Goals

**Goals:** una sola función `listar_productos(tipo)` que usan la API y la página.

**Non-Goals:** ORM, migraciones y capas de repositorio o servicio.

## Decisions

- **SQLite con `sqlite3` de la librería estándar** y consultas con parámetros. Un ORM sería una dependencia más para una sola tabla. La ruta del fichero sale de `settings.db_path` (por defecto `productos.db`, ya ignorado en `.gitignore`). Los tests apuntan a una BD temporal.
- **Tabla y semilla en el `lifespan` de la app.** Se usa `CREATE TABLE IF NOT EXISTS` y la semilla se inserta solo si `COUNT(*) = 0`.
- **`tipo` y `unidad` como `Enum` de Python.** FastAPI valida el query param con ellos.
- **Errores:** handlers de `RequestValidationError` y `Exception` que devuelven `{codigo, mensaje, errores[]}` en `/api/*`. Un tipo inválido en la página responde 422 con un mensaje legible (supuesto: el ticket no lo especifica).
- **HTMX:** el `select` hace `hx-get="/productos"` con `hx-target` en la tabla. Si llega la cabecera `HX-Request`, se devuelve solo el fragmento de la tabla. Sin JavaScript, un botón «Filtrar» envía el formulario GET.

## Risks / Trade-offs

- [Conexión nueva por petición] → Suficiente para este volumen. Se revisa si crece.
