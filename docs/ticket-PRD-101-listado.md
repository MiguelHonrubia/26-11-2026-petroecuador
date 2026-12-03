# PRD-101 — Listado de productos combustibles

> Datos sintéticos para formación. Ningún dato real de Petroecuador.

## Contexto

El área comercial necesita consultar el catálogo de productos combustibles: qué productos existen y en qué unidad se miden. Este ticket cubre la consulta, por API y en una página web. El alta llega en PRD-102.

## Modelo

| Campo | Tipo | Reglas |
|---|---|---|
| `codigo` | texto | Formato `AAA-000`: tres letras mayúsculas, guion y tres dígitos (ej. `GAS-001`). Único. |
| `nombre` | texto | Entre 1 y 100 caracteres. |
| `tipo` | catálogo | `GASOLINA`, `DIESEL`, `JET_FUEL`, `GLP` |
| `unidad` | catálogo | `GALON`, `BARRIL`, `KG` |
| `activo` | booleano | |

## Datos iniciales (semilla)

Al arrancar, si la tabla está vacía, se cargan estos tres productos:

| codigo | nombre | tipo | unidad |
|---|---|---|---|
| `GAS-001` | Gasolina extra | `GASOLINA` | `GALON` |
| `DSL-001` | Diésel premium | `DIESEL` | `GALON` |
| `GLP-001` | GLP doméstico | `GLP` | `KG` |

## Contrato

**API**

| Método | Ruta | Éxito | Errores |
|---|---|---|---|
| `GET` | `/api/productos?tipo=<tipo>` | `200` con la lista ordenada por `codigo` | `422` si `tipo` no es del catálogo |

Formato de error de la API (todas las respuestas de error):

```json
{ "codigo": "VALIDACION", "mensaje": "Los datos no son válidos", "errores": [{ "campo": "tipo", "detalle": "Valor fuera del catálogo" }] }
```

**Página**

| Ruta | Qué muestra |
|---|---|
| `/productos` | Título «Productos combustibles», un desplegable para filtrar por tipo y una tabla con código, nombre, tipo y unidad, ordenada por código. Enlace «Productos» en el menú. |

Sigue las reglas de la sección Frontal de `AGENTS.md` (Jinja2, HTMX, Pico.css sin clases).

## Criterios de aceptación

- **CA-1 · Listado ordenado (API)**
  DADO los productos de la semilla, CUANDO hago `GET /api/productos`, ENTONCES recibo `200` con los tres productos ordenados por `codigo` (`DSL-001`, `GAS-001`, `GLP-001`).
- **CA-2 · Filtro por tipo (API)**
  DADO los productos de la semilla, CUANDO hago `GET /api/productos?tipo=DIESEL`, ENTONCES solo recibo `DSL-001`.
- **CA-3 · Tipo inválido (API)**
  DADO un `tipo` fuera del catálogo, CUANDO filtro por él, ENTONCES recibo `422` con el error en el campo `tipo`.
- **CA-4 · Sin resultados (API)**
  DADO un filtro sin coincidencias (ej. `?tipo=JET_FUEL`), CUANDO consulto, ENTONCES recibo `200` con una lista vacía, no un error.
- **CA-5 · Semilla idempotente**
  DADO que la tabla ya tiene datos, CUANDO la aplicación arranca de nuevo, ENTONCES la semilla no duplica productos.
- **CA-6 · Errores seguros (API)**
  DADO cualquier error de la API, CUANDO el sistema responde, ENTONCES usa el formato `{codigo, mensaje, errores[]}` y nunca devuelve trazas internas ni consultas SQL.
- **CA-7 · Página de listado**
  DADO los productos de la semilla, CUANDO abro `/productos`, ENTONCES veo una tabla con los tres productos ordenados por código, con sus columnas código, nombre, tipo y unidad.
- **CA-8 · Filtro en la página**
  DADO la página de listado, CUANDO elijo «DIESEL» en el desplegable, ENTONCES la tabla se actualiza sin recargar la página (HTMX) y solo muestra `DSL-001`. Con `/productos?tipo=DIESEL` se ve lo mismo sin JavaScript. Si no hay coincidencias, la página muestra «No hay productos de este tipo».

## Fuera de alcance

Alta, edición, borrado, autenticación y paginación.

## Notas técnicas

- Persistencia en SQLite (regla de la plantilla).
- La API y la página usan la misma función de consulta.
- Tests de integración para la API, la página y la semilla; tests unitarios si aparece lógica pura.
- Cobertura total ≥ 80 % con `uv run python scripts/cobertura.py`.
