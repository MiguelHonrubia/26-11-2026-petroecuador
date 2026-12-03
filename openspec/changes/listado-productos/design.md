# Design

## Context

Primera funcionalidad con datos: no hay base de datos ni manejo de errores propio (ver proposal.md).

## Goals / Non-Goals

**Goals:** una función `listar_productos(tipo)` que usan la API y la página.

**Non-Goals:** ORM, migraciones, capa de repositorio.

## Decisions

- **SQLite con `sqlite3` de la stdlib**, consultas con parámetros y una conexión por petición. Ruta en `settings.database_path` (por defecto `productos.db`, ya ignorado por `*.db`). Alternativa SQLAlchemy: dependencia innecesaria para una tabla.
- **Tablas y semilla en el `lifespan`** de FastAPI: `CREATE TABLE IF NOT EXISTS` + `INSERT` solo si `COUNT(*) = 0`.
- **Catálogos como `StrEnum`**: FastAPI valida `tipo` y Pydantic serializa el modelo `Producto`.
- **Manejadores globales** de `RequestValidationError` y `Exception` para rutas `/api/` que devuelven `{codigo, mensaje, errores}`; `detalle` «Valor fuera del catálogo» para enums.
- **HTMX**: el `<select>` está en un `form` GET con `hx-get="/productos" hx-target` a la tabla; si llega `HX-Request` se devuelve solo el parcial `_tabla.html`. Sin JS, botón «Filtrar».
- **Tests**: fixture que apunta `database_path` a un fichero en `tmp_path`.

## Risks / Trade-offs

- [`activo` no se usa aún] → se guarda y expone; el filtro llegará si una spec lo pide.
