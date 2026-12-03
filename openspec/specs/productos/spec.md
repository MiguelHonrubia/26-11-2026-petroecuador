# productos Specification

## Purpose

Permite al área comercial consultar el catálogo de productos combustibles (código, nombre, tipo y unidad), por API y en una página web, con filtro por tipo.

## Requirements

### Requirement: Modelo de producto
Cada producto SHALL tener `codigo` único con formato `AAA-000` (tres letras mayúsculas, guion, tres dígitos), `nombre` de 1 a 100 caracteres, `tipo` del catálogo `GASOLINA`, `DIESEL`, `JET_FUEL`, `GLP`, `unidad` del catálogo `GALON`, `BARRIL`, `KG` y `activo` booleano.

#### Scenario: Producto de la API con todos sus campos
- **WHEN** se consulta `GET /api/productos`
- **THEN** cada elemento incluye `codigo`, `nombre`, `tipo`, `unidad` y `activo`

### Requirement: Semilla idempotente
Al arrancar, si no hay productos, el sistema SHALL cargar `GAS-001` (Gasolina extra, GASOLINA, GALON), `DSL-001` (Diésel premium, DIESEL, GALON) y `GLP-001` (GLP doméstico, GLP, KG), activos. Si ya hay productos, MUST NOT añadir ni duplicar ninguno.

#### Scenario: Primer arranque con la tabla vacía
- **WHEN** la aplicación arranca sin productos
- **THEN** existen los tres productos de la semilla

#### Scenario: Arranque con datos (CA-5)
- **WHEN** la aplicación arranca de nuevo con la tabla ya poblada
- **THEN** sigue habiendo exactamente los mismos productos, sin duplicados

### Requirement: Listado ordenado por API
`GET /api/productos` SHALL responder `200` con todos los productos ordenados por `codigo` ascendente.

#### Scenario: Listado de la semilla (CA-1)
- **WHEN** se hace `GET /api/productos` con los productos de la semilla
- **THEN** se recibe `200` con `DSL-001`, `GAS-001`, `GLP-001` en ese orden

### Requirement: Filtro por tipo en la API
`GET /api/productos?tipo=<tipo>` SHALL devolver solo los productos de ese tipo, ordenados por `codigo`. Un tipo fuera del catálogo MUST responder `422` con el error en el campo `tipo`.

#### Scenario: Filtro DIESEL (CA-2)
- **WHEN** se hace `GET /api/productos?tipo=DIESEL`
- **THEN** se recibe `200` y solo `DSL-001`

#### Scenario: Tipo inválido (CA-3)
- **WHEN** se hace `GET /api/productos?tipo=KEROSENO`
- **THEN** se recibe `422` con un error cuyo `campo` es `tipo`

#### Scenario: Sin coincidencias (CA-4)
- **WHEN** se hace `GET /api/productos?tipo=JET_FUEL`
- **THEN** se recibe `200` con una lista vacía

### Requirement: Página de listado
`/productos` SHALL mostrar el título «Productos combustibles», un desplegable de tipo y una tabla con columnas código, nombre, tipo y unidad, ordenada por código. El menú de todas las páginas SHALL incluir el enlace «Productos» a `/productos`.

#### Scenario: Página con la semilla (CA-7)
- **WHEN** se abre `/productos`
- **THEN** se recibe `200` con la tabla de los tres productos en orden `DSL-001`, `GAS-001`, `GLP-001`

#### Scenario: Enlace en el menú
- **WHEN** se abre cualquier página
- **THEN** el menú contiene un enlace «Productos» a `/productos`

### Requirement: Filtro por tipo en la página
Al elegir un tipo en el desplegable, la tabla SHALL actualizarse sin recargar la página. `/productos?tipo=<tipo>` SHALL mostrar el mismo resultado sin JavaScript. Si no hay coincidencias, la página SHALL mostrar «No hay productos de este tipo».

#### Scenario: Filtro DIESEL sin JavaScript (CA-8)
- **WHEN** se abre `/productos?tipo=DIESEL`
- **THEN** la tabla solo muestra `DSL-001`

#### Scenario: Filtro con HTMX (CA-8)
- **WHEN** el desplegable pide `/productos?tipo=DIESEL` con la cabecera `HX-Request`
- **THEN** la respuesta contiene solo el fragmento de la tabla con `DSL-001`, sin la página completa

#### Scenario: Sin coincidencias en la página (CA-8)
- **WHEN** se abre `/productos?tipo=JET_FUEL`
- **THEN** la página muestra «No hay productos de este tipo»

#### Scenario: Tipo inválido en la página
- **WHEN** se abre `/productos?tipo=KEROSENO`
- **THEN** se recibe `422` y la página indica que el tipo no es válido, sin trazas internas
