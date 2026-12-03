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
