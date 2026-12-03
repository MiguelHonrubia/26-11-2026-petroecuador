# Spec Delta

## ADDED Requirements

### Requirement: Error de recurso duplicado
Cuando se intenta crear un recurso que ya existe, la API SHALL responder `409` con el formato común, `codigo` `DUPLICADO` y un error en el campo que identifica al recurso.

#### Scenario: Producto duplicado
- **WHEN** se hace `POST /api/productos` con `codigo` `GAS-001`, que ya existe
- **THEN** se recibe `409` con `codigo` `DUPLICADO` y `errores` con `{ "campo": "codigo", "detalle": "Ya existe un producto con ese código" }`

### Requirement: Detalles de error en español
El `detalle` de cada error de validación SHALL ser un texto en español comprensible para el usuario: «Campo obligatorio» si falta o está vacío, «Formato AAA-000 (ej. GAS-001)» para el código, «Máximo 100 caracteres» si es demasiado largo y «Valor fuera del catálogo» para catálogos. Las reglas de negocio SHALL dar su propio mensaje.

#### Scenario: Código con formato incorrecto
- **WHEN** se hace `POST /api/productos` con `codigo` `dsl-2`
- **THEN** el error en `codigo` tiene `detalle` «Formato AAA-000 (ej. GAS-001)»

#### Scenario: Campo ausente
- **WHEN** se hace `POST /api/productos` sin `nombre`
- **THEN** el error en `nombre` tiene `detalle` «Campo obligatorio»
