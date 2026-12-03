# productos Specification

## Purpose

Catálogo de productos combustibles que el área comercial consulta por API y en una página web, con filtro por tipo de producto.

## Requirements

### Requirement: Modelo de producto
El sistema SHALL guardar cada producto con `codigo` (formato `AAA-000`, único), `nombre` (1 a 100 caracteres), `tipo` (`GASOLINA`, `DIESEL`, `JET_FUEL`, `GLP`), `unidad` (`GALON`, `BARRIL`, `KG`) y `activo` (booleano).

#### Scenario: Producto de la semilla con todos sus campos
- **WHEN** consulto `GET /api/productos`
- **THEN** cada producto incluye `codigo`, `nombre`, `tipo`, `unidad` y `activo`

### Requirement: Semilla inicial idempotente
Al arrancar, si la tabla de productos está vacía, el sistema SHALL cargar `GAS-001` (Gasolina extra, GASOLINA, GALON), `DSL-001` (Diésel premium, DIESEL, GALON) y `GLP-001` (GLP doméstico, GLP, KG), activos. Si ya hay datos, MUST NOT añadir ni duplicar productos.

#### Scenario: Primera carga con la tabla vacía
- **WHEN** la aplicación arranca con la tabla vacía
- **THEN** la tabla contiene los tres productos de la semilla

#### Scenario: Arranque con datos existentes
- **GIVEN** la tabla ya tiene datos
- **WHEN** la aplicación arranca de nuevo
- **THEN** el número de productos no cambia

### Requirement: Listado de productos por API
`GET /api/productos` SHALL devolver `200` con la lista de productos ordenada por `codigo`.

#### Scenario: Listado ordenado
- **GIVEN** los productos de la semilla
- **WHEN** hago `GET /api/productos`
- **THEN** recibo `200` con `DSL-001`, `GAS-001` y `GLP-001`, en ese orden

### Requirement: Filtro por tipo en la API
`GET /api/productos?tipo=<tipo>` SHALL devolver solo los productos de ese tipo, ordenados por `codigo`. Un filtro válido sin coincidencias MUST devolver `200` con una lista vacía. Un `tipo` fuera del catálogo MUST devolver `422` con el error en el campo `tipo`.

#### Scenario: Filtro con coincidencias
- **WHEN** hago `GET /api/productos?tipo=DIESEL`
- **THEN** recibo `200` y solo `DSL-001`

#### Scenario: Filtro sin coincidencias
- **WHEN** hago `GET /api/productos?tipo=JET_FUEL`
- **THEN** recibo `200` con una lista vacía

#### Scenario: Tipo fuera del catálogo
- **WHEN** hago `GET /api/productos?tipo=CARBON`
- **THEN** recibo `422` con un error cuyo `campo` es `tipo`

### Requirement: Formato seguro de errores de la API
Toda respuesta de error de la API SHALL tener la forma `{"codigo", "mensaje", "errores": [{"campo", "detalle"}]}` y MUST NOT incluir trazas internas, rutas ni consultas SQL. Los errores de validación usan `codigo` `VALIDACION` y `mensaje` «Los datos no son válidos».

#### Scenario: Error de validación con el formato común
- **WHEN** hago `GET /api/productos?tipo=CARBON`
- **THEN** el cuerpo es `{"codigo": "VALIDACION", "mensaje": "Los datos no son válidos", "errores": [{"campo": "tipo", "detalle": "Valor fuera del catálogo"}]}`

#### Scenario: Error inesperado sin detalles internos
- **WHEN** la API falla por un error interno
- **THEN** responde `500` con el formato común y sin trazas, rutas ni SQL

### Requirement: Página de listado de productos
`/productos` SHALL mostrar el título «Productos combustibles», un desplegable para filtrar por tipo y una tabla con código, nombre, tipo y unidad ordenada por código. El menú común SHALL incluir el enlace «Productos».

#### Scenario: Página con los productos de la semilla
- **WHEN** abro `/productos`
- **THEN** veo `200`, el título, el desplegable y una tabla con `DSL-001`, `GAS-001` y `GLP-001` en ese orden

#### Scenario: Enlace en el menú
- **WHEN** abro cualquier página
- **THEN** el menú tiene un enlace «Productos» a `/productos`

### Requirement: Filtro por tipo en la página
Al elegir un tipo en el desplegable, la tabla SHALL actualizarse sin recargar la página. `/productos?tipo=<tipo>` SHALL mostrar el mismo resultado sin JavaScript. Sin coincidencias, la página SHALL mostrar «No hay productos de este tipo». Un tipo fuera del catálogo MUST responder `422` sin trazas internas.

#### Scenario: Filtro sin JavaScript
- **WHEN** abro `/productos?tipo=DIESEL`
- **THEN** la tabla solo muestra `DSL-001` y el desplegable tiene «DIESEL» seleccionado

#### Scenario: Filtro con HTMX
- **WHEN** elijo «DIESEL» en el desplegable
- **THEN** solo se reemplaza la tabla y muestra `DSL-001`

#### Scenario: Página sin coincidencias
- **WHEN** abro `/productos?tipo=JET_FUEL`
- **THEN** veo «No hay productos de este tipo»

#### Scenario: Tipo inválido en la página
- **WHEN** abro `/productos?tipo=CARBON`
- **THEN** recibo `422` con un mensaje de error legible
