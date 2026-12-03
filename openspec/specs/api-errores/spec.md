# api-errores Specification

## Purpose

Define un formato común y seguro para todas las respuestas de error de la API, de modo que los clientes las traten igual y nunca vean detalles internos.

## Requirements

### Requirement: Formato común de error
Toda respuesta de error bajo `/api/` SHALL tener el cuerpo `{ "codigo": <texto>, "mensaje": <texto>, "errores": [{ "campo": <texto>, "detalle": <texto> }] }`. Los errores de validación SHALL usar `codigo` `VALIDACION` y `mensaje` «Los datos no son válidos».

#### Scenario: Error de validación de un parámetro (CA-3)
- **WHEN** se hace `GET /api/productos?tipo=KEROSENO`
- **THEN** se recibe `422` con `codigo` `VALIDACION`, `mensaje` «Los datos no son válidos» y `errores` con `{ "campo": "tipo", "detalle": "Valor fuera del catálogo" }`

### Requirement: Errores sin detalles internos
Las respuestas de error de la API MUST NOT incluir trazas, rutas de ficheros ni consultas SQL. Un error inesperado SHALL responder `500` con el formato común, `codigo` `ERROR_INTERNO` y `errores` vacío.

#### Scenario: Error inesperado (CA-6)
- **WHEN** la consulta de productos falla de forma inesperada
- **THEN** se recibe `500` con el formato común y el cuerpo no contiene `Traceback`, `SELECT` ni rutas de ficheros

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
