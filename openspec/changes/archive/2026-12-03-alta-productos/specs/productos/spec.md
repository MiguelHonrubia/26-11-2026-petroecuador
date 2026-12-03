# Spec Delta

## ADDED Requirements

### Requirement: Alta de producto por API
`POST /api/productos` con `codigo`, `nombre`, `tipo` y `unidad` SHALL guardar el producto con `activo = true` y responder `201` con el producto creado. El producto MUST aparecer después en el listado en su posición por código.

#### Scenario: Alta válida visible en el listado
- **GIVEN** los productos de la semilla
- **WHEN** hago `POST /api/productos` con `{"codigo": "DSL-002", "nombre": "Diésel industrial", "tipo": "DIESEL", "unidad": "BARRIL"}`
- **THEN** recibo `201` con ese producto y `activo = true`
- **AND** `GET /api/productos` devuelve cuatro productos con `DSL-002` entre `DSL-001` y `GAS-001`

### Requirement: Validación de campos del alta
Todos los campos del alta SHALL ser obligatorios. `codigo` MUST cumplir `AAA-000`, `nombre` MUST tener entre 1 y 100 caracteres y `tipo` y `unidad` MUST ser de su catálogo. Si no se cumple, la API MUST responder `422` con el formato común de error y un error en cada campo afectado, y MUST NOT guardar nada.

#### Scenario: Código con formato incorrecto
- **WHEN** doy de alta un producto con `codigo` `dsl-2`
- **THEN** recibo `422` con un error cuyo `campo` es `codigo`

#### Scenario: Tipo o unidad fuera del catálogo
- **WHEN** doy de alta un producto con `tipo` `CARBON` o con `unidad` `LITRO`
- **THEN** recibo `422` con un error en ese campo

#### Scenario: Nombre vacío o demasiado largo
- **WHEN** doy de alta un producto con `nombre` vacío o de 101 caracteres
- **THEN** recibo `422` con un error cuyo `campo` es `nombre`

#### Scenario: Campo obligatorio ausente
- **WHEN** doy de alta un producto sin `unidad`
- **THEN** recibo `422` con un error cuyo `campo` es `unidad`

### Requirement: Unidad compatible con el tipo
El sistema SHALL aceptar el `GLP` solo en `KG` y el resto de tipos solo en `GALON` o `BARRIL`. Una combinación no permitida MUST responder `422` con el error en el campo `unidad`.

#### Scenario: GLP en una unidad que no es KG
- **WHEN** doy de alta un producto `GLP` con unidad `GALON`
- **THEN** recibo `422` con un error cuyo `campo` es `unidad`

#### Scenario: Tipo líquido en KG
- **WHEN** doy de alta un producto `DIESEL` con unidad `KG`
- **THEN** recibo `422` con un error cuyo `campo` es `unidad`

### Requirement: Código de producto único
Si ya existe un producto con el mismo `codigo`, el alta SHALL responder `409` con el formato común de error y el error en el campo `codigo`. El listado MUST quedar igual.

#### Scenario: Código duplicado
- **GIVEN** el producto `GAS-001` de la semilla
- **WHEN** doy de alta otro producto con código `GAS-001`
- **THEN** recibo `409` con un error cuyo `campo` es `codigo`
- **AND** `GET /api/productos` sigue devolviendo tres productos

### Requirement: Formulario de alta
`/productos/nuevo` SHALL mostrar un formulario con código, nombre, tipo (desplegable) y unidad (desplegable). Al enviarlo, la página MUST aplicar las mismas reglas que la API. Si el alta es correcta, SHALL redirigir con `303` a `/productos?nuevo=<codigo>`. Si no, SHALL volver a mostrar el formulario con `422`, los valores enviados, el mensaje junto a cada campo erróneo y ese campo con `aria-invalid="true"`.

#### Scenario: Formulario vacío
- **WHEN** abro `/productos/nuevo`
- **THEN** veo `200` y un formulario con los campos código, nombre, tipo y unidad

#### Scenario: Alta correcta desde el formulario
- **WHEN** envío el formulario con `DSL-002`, «Diésel industrial», `DIESEL` y `BARRIL`
- **THEN** recibo `303` a `/productos?nuevo=DSL-002`

#### Scenario: Código duplicado en el formulario
- **WHEN** envío el formulario con el código `GAS-001`
- **THEN** recibo `422`, veo lo que escribí, un mensaje junto al código y el campo código con `aria-invalid="true"`

#### Scenario: GLP en GALON en el formulario
- **WHEN** envío el formulario con tipo `GLP` y unidad `GALON`
- **THEN** recibo `422`, un mensaje junto a la unidad y el campo unidad con `aria-invalid="true"`

### Requirement: Resaltado del producto recién creado
`/productos?nuevo=<codigo>` SHALL mostrar el listado con la fila de ese producto resaltada (`<mark>`). Un código que no esté en la tabla MUST NOT producir un error.

#### Scenario: Del formulario al listado
- **GIVEN** que he dado de alta `DSL-002`
- **WHEN** abro `/productos?nuevo=DSL-002`
- **THEN** veo cuatro productos y la fila de `DSL-002` aparece resaltada con `<mark>`

## MODIFIED Requirements

### Requirement: Página de listado de productos
`/productos` SHALL mostrar el título «Productos combustibles», un botón «Nuevo producto» que lleva a `/productos/nuevo`, un desplegable para filtrar por tipo y una tabla con código, nombre, tipo y unidad ordenada por código. El menú común SHALL incluir el enlace «Productos».

#### Scenario: Página con los productos de la semilla
- **WHEN** abro `/productos`
- **THEN** veo `200`, el título, el desplegable y una tabla con `DSL-001`, `GAS-001` y `GLP-001` en ese orden

#### Scenario: Enlace en el menú
- **WHEN** abro cualquier página
- **THEN** el menú tiene un enlace «Productos» a `/productos`

#### Scenario: Botón para dar de alta
- **WHEN** abro `/productos`
- **THEN** veo un botón «Nuevo producto» que enlaza a `/productos/nuevo`
