# Spec Delta

## ADDED Requirements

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
