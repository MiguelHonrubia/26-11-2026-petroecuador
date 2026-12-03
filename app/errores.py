"""Mensajes de error por campo, comunes a la API y a las páginas."""

from typing import Any

MENSAJES = {
    "missing": "Campo obligatorio",
    "string_too_short": "Campo obligatorio",
    "string_pattern_mismatch": "Formato AAA-000 (ej. GAS-001)",
    "enum": "Valor fuera del catálogo",
}


def detalle(error: dict[str, Any]) -> str:
    """Texto en español para un error de Pydantic. Nunca devuelve detalles internos."""
    if error.get("input") == "":  # campo de formulario que se deja en blanco
        return "Campo obligatorio"
    if error["type"] == "value_error":  # regla de negocio: su propio mensaje
        return str(error["ctx"]["error"])
    if error["type"] == "string_too_long":
        return f"Máximo {error['ctx']['max_length']} caracteres"
    return MENSAJES.get(error["type"], "Valor no válido")


def errores_por_campo(errores: list[dict[str, Any]]) -> list[dict[str, str]]:
    return [{"campo": str(error["loc"][-1]), "detalle": detalle(error)} for error in errores]
