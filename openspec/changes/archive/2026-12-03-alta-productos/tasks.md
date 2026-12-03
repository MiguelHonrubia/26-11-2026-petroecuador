# Tasks

## 1. Lógica del alta

- [x] 1.1 Crear `ProductoNuevo` con la regla tipo/unidad en `unidad` y hacer que `Producto` herede de él; verificar con tests unitarios de la regla (CA-6) y del formato de código (CA-2)
- [x] 1.2 Crear `app/errores.py` con `errores_por_campo` (mensajes en español) y usarlo en el manejador de validación de `app/main.py`; verificar con tests unitarios de cada mensaje y que los tests de PRD-101 siguen pasando
- [x] 1.3 Implementar `dar_de_alta(nuevo)` con `activo = true` y `ProductoDuplicado` si el código existe; verificar con tests de integración sobre BD en `tmp_path` (alta y duplicado sin cambiar el catálogo)

## 2. API

- [x] 2.1 Añadir `POST /api/productos` (201) y el manejador `ProductoDuplicado` → `409 DUPLICADO`; verificar con tests de integración CA-1 a CA-6 y campo ausente

## 3. Páginas

- [x] 3.1 Crear `/productos/nuevo` (GET y POST) con `nuevo.html`: 303 a `/productos?nuevo=<codigo>` o 422 con valores, mensajes y `aria-invalid`; verificar con tests de integración CA-8 (duplicado y GLP en GALON) y mismo mensaje que la API (CA-7)
- [x] 3.2 Añadir el botón «Nuevo producto» en `listado.html` y el resaltado `<mark>` en `_tabla.html`; verificar con tests de integración del botón y de CA-9
- [x] 3.3 Comprobar a mano en el navegador el alta de `DSL-002` desde el formulario y un error de GLP en GALON

## 4. Cierre

- [x] 4.1 Ejecutar Comprobar (`uv run ruff check . && uv run ruff format --check . && uv run python -m pytest`) y `uv run python scripts/cobertura.py` (≥ 80 %); sin dependencias nuevas, no hace falta Auditar

## Workflow follow-up

- Archivar el cambio con `/openspec-archive-change` tras la revisión.
