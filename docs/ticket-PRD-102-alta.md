# PRD-102 — Alta de un producto combustible

> Datos sintéticos para formación. Ningún dato real de Petroecuador.

## Contexto

Sobre el listado de PRD-101, el área comercial necesita dar de alta nuevos productos, por API y desde un formulario web. Un producto dado de alta debe aparecer en el listado, en su posición por código.

Depende de: **PRD-101** (modelo, listado, página, semilla y formato de error ya existen).

## Reglas del alta

| Campo | Reglas |
|---|---|
| `codigo` | Obligatorio. Formato `AAA-000`. Único. |
| `nombre` | Obligatorio. Entre 1 y 100 caracteres. |
| `tipo` | Obligatorio. Del catálogo: `GASOLINA`, `DIESEL`, `JET_FUEL`, `GLP`. |
| `unidad` | Obligatorio. Del catálogo: `GALON`, `BARRIL`, `KG`. |
| `activo` | Lo asigna el sistema: `true` al dar de alta. |

Regla de negocio: el `GLP` solo se mide en `KG`; el resto de tipos, en `GALON` o `BARRIL`.

## Contrato

**API**

| Método | Ruta | Éxito | Errores |
|---|---|---|---|
| `POST` | `/api/productos` | `201` con el producto creado | `409` código duplicado · `422` validación |

Mismo formato de error que PRD-101: `{codigo, mensaje, errores[]}`.

**Páginas**

| Ruta | Qué hace |
|---|---|
| `/productos` | Añade un botón «Nuevo producto» que lleva al formulario. |
| `/productos/nuevo` (GET) | Formulario con código, nombre, tipo (desplegable) y unidad (desplegable). |
| `/productos/nuevo` (POST) | Si es válido, da de alta y redirige (303) a `/productos?nuevo=<codigo>`. Si no, vuelve a mostrar el formulario con los errores (422). |

Sigue las reglas de la sección Frontal de `AGENTS.md`.

## Criterios de aceptación

- **CA-1 · Alta válida y visible en el listado**
  DADO el producto `{"codigo": "DSL-002", "nombre": "Diésel industrial", "tipo": "DIESEL", "unidad": "BARRIL"}`, CUANDO hago `POST /api/productos`, ENTONCES recibo `201` con `activo = true`, y `GET /api/productos` devuelve cuatro productos con `DSL-002` entre `DSL-001` y `GAS-001`.
- **CA-2 · Formato de código**
  DADO un código que no cumple `AAA-000`, CUANDO lo doy de alta, ENTONCES recibo `422` con el error en `codigo`.
- **CA-3 · Código duplicado**
  DADO el producto `GAS-001` de la semilla, CUANDO doy de alta otro con el mismo código, ENTONCES recibo `409` y el listado sigue igual.
- **CA-4 · Catálogos**
  DADO un `tipo` o una `unidad` fuera del catálogo, CUANDO lo doy de alta, ENTONCES recibo `422` con el error en ese campo.
- **CA-5 · Nombre**
  DADO un nombre vacío o de más de 100 caracteres, CUANDO lo doy de alta, ENTONCES recibo `422` con el error en `nombre`.
- **CA-6 · Unidad compatible con el tipo**
  DADO un `GLP` con unidad distinta de `KG`, o un tipo líquido con unidad `KG`, CUANDO lo doy de alta, ENTONCES recibo `422` con el error en `unidad`.
- **CA-7 · Sin duplicar lógica**
  DADO cualquier alta, por API o por formulario, CUANDO se valida y se guarda, ENTONCES se usa la misma función de alta y el mismo manejador de errores de PRD-101. Nada de la validación se copia en la página.
- **CA-8 · Formulario con errores**
  DADO el formulario con un código duplicado o un GLP en `GALON`, CUANDO lo envío, ENTONCES vuelvo a ver el formulario con lo que escribí, el mensaje junto al campo erróneo, ese campo marcado con `aria-invalid="true"` y estado `422`.
- **CA-9 · Del formulario al listado**
  DADO el formulario con `DSL-002` válido, CUANDO lo envío, ENTONCES llego a `/productos?nuevo=DSL-002`, veo cuatro productos y la fila de `DSL-002` aparece resaltada (por ejemplo con `<mark>`).

## Fuera de alcance

Edición, borrado, autenticación y paginación.

## Notas técnicas

- Tests unitarios para la regla tipo/unidad (CA-6) y el formato de código (CA-2).
- Tests de integración para la API (CA-1 a CA-5) y para el formulario (CA-8 y CA-9).
- Cobertura total ≥ 80 % con `uv run python scripts/cobertura.py`.
