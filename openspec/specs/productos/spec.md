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

### Requirement: Alta de producto por API
`POST /api/productos` con `codigo`, `nombre`, `tipo` y `unidad` SHALL crear el producto con `activo = true` y responder `201` con el producto creado. Los campos SHALL cumplir las reglas del modelo de producto y todos son obligatorios. Un dato no válido MUST responder `422` con el error en ese campo.

#### Scenario: Alta válida visible en el listado (CA-1)
- **WHEN** se envía `{"codigo": "DSL-002", "nombre": "Diésel industrial", "tipo": "DIESEL", "unidad": "BARRIL"}` a `POST /api/productos`
- **THEN** se recibe `201` con ese producto y `activo = true`
- **AND** `GET /api/productos` devuelve cuatro productos con `DSL-002` entre `DSL-001` y `GAS-001`

#### Scenario: Código con formato incorrecto (CA-2)
- **WHEN** se da de alta un producto con `codigo` `dsl-2`
- **THEN** se recibe `422` con un error en `codigo`

#### Scenario: Tipo o unidad fuera del catálogo (CA-4)
- **WHEN** se da de alta un producto con `tipo` `KEROSENO` o con `unidad` `LITRO`
- **THEN** se recibe `422` con un error en ese campo

#### Scenario: Nombre vacío o demasiado largo (CA-5)
- **WHEN** se da de alta un producto con `nombre` vacío o de 101 caracteres
- **THEN** se recibe `422` con un error en `nombre`

#### Scenario: Campo obligatorio ausente
- **WHEN** se da de alta un producto sin `unidad`
- **THEN** se recibe `422` con un error en `unidad`

### Requirement: Código único en el alta
El alta de un producto cuyo `codigo` ya existe MUST responder `409` con el error en `codigo` y MUST NOT modificar el catálogo.

#### Scenario: Código duplicado (CA-3)
- **WHEN** se da de alta otro producto con `codigo` `GAS-001`
- **THEN** se recibe `409` con un error en `codigo`
- **AND** `GET /api/productos` sigue devolviendo los mismos tres productos

### Requirement: Unidad compatible con el tipo
Un producto de tipo `GLP` SHALL medirse solo en `KG`; los demás tipos SHALL medirse solo en `GALON` o `BARRIL`. Una combinación incompatible MUST responder `422` con el error en `unidad`.

#### Scenario: GLP en galones (CA-6)
- **WHEN** se da de alta un `GLP` con `unidad` `GALON`
- **THEN** se recibe `422` con un error en `unidad`

#### Scenario: Líquido en kilos (CA-6)
- **WHEN** se da de alta un `DIESEL` con `unidad` `KG`
- **THEN** se recibe `422` con un error en `unidad`

### Requirement: Mismas reglas en API y formulario
El alta por API y por formulario SHALL aplicar exactamente las mismas reglas y producir los mismos mensajes de error por campo.

#### Scenario: Mismo error en ambos canales (CA-7)
- **WHEN** se da de alta un `GLP` en `GALON` por API y por formulario
- **THEN** ambos responden `422` con el mismo mensaje en `unidad`

### Requirement: Formulario de alta
`GET /productos/nuevo` SHALL mostrar un formulario con código, nombre, tipo (desplegable) y unidad (desplegable). La página `/productos` SHALL tener un botón «Nuevo producto» que lleve a ese formulario. El formulario SHALL funcionar sin JavaScript.

#### Scenario: Abrir el formulario
- **WHEN** se abre `/productos/nuevo`
- **THEN** se recibe `200` con los campos código, nombre, tipo y unidad

#### Scenario: Botón en el listado
- **WHEN** se abre `/productos`
- **THEN** la página contiene un enlace «Nuevo producto» a `/productos/nuevo`

### Requirement: Envío del formulario de alta
Un envío válido a `POST /productos/nuevo` SHALL dar de alta el producto y redirigir con `303` a `/productos?nuevo=<codigo>`. Un envío no válido SHALL responder `422` con el formulario, los valores escritos, el mensaje junto a cada campo erróneo y `aria-invalid="true"` en ese campo.

#### Scenario: Del formulario al listado (CA-9)
- **WHEN** se envía el formulario con `DSL-002` válido
- **THEN** se recibe `303` a `/productos?nuevo=DSL-002`
- **AND** esa página muestra cuatro productos con la fila de `DSL-002` resaltada con `<mark>`

#### Scenario: Código duplicado en el formulario (CA-8)
- **WHEN** se envía el formulario con `codigo` `GAS-001`
- **THEN** se recibe `422` con el formulario, los valores escritos, el mensaje junto a código y `aria-invalid="true"` en código

#### Scenario: GLP en galones en el formulario (CA-8)
- **WHEN** se envía el formulario con `tipo` `GLP` y `unidad` `GALON`
- **THEN** se recibe `422` con el mensaje junto a unidad y `aria-invalid="true"` en unidad
