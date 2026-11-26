"""Hook PreToolUse de Claude Code: impide que el agente lea o toque ficheros .env.

Las reglas `deny` de .claude/settings.json solo bloquean comandos exactos (`cat .env`),
pero no `head .env`, `Get-Content .env`, `python -c "open('.env')"`… Este hook revisa
la ruta (Read, Edit, Write, Grep…) o el comando completo (Bash, PowerShell) y bloquea
cualquier referencia a `.env` o `.env.<algo>`, salvo `.env.example`.

Claude Code le pasa la llamada por stdin en JSON. Salir con código 2 bloquea la
herramienta y el mensaje de stderr le llega al agente.
"""

import json
import re
import sys

# `.env` como nombre de fichero (precedido de inicio, espacio, comilla, / o \),
# opcionalmente con sufijo (.env.local, .env.production), pero no `.env.example`.
# No coincide con `templates.env`, `.venv` ni `.envrc`.
FICHERO_ENV = re.compile(r"(?<![\w.-])\.env(?![\w-])(?!\.example\b)")

# Comandos que necesita SETUP.md y no leen el contenido del .env.
COMANDOS_PERMITIDOS = {"cp .env.example .env", "Copy-Item .env.example .env"}

# Campos de cada herramienta que contienen rutas. En Edit/Write no se mira el
# contenido: un fichero puede mencionar ".env" (p. ej. app/config.py) sin tocarlo.
CAMPOS_RUTA = ("file_path", "path", "notebook_path", "glob", "pattern")
HERRAMIENTAS_DE_COMANDO = {"Bash", "PowerShell"}


def motivo_bloqueo(herramienta: str, entrada: dict) -> str | None:
    """Devuelve el motivo si la llamada toca un .env, o None si se puede ejecutar."""
    if herramienta in HERRAMIENTAS_DE_COMANDO:
        comando = str(entrada.get("command", "")).strip()
        if comando in COMANDOS_PERMITIDOS:
            return None
        if FICHERO_ENV.search(comando):
            return f"el comando hace referencia a un fichero .env: {comando!r}"
        return None

    campos = CAMPOS_RUTA if herramienta != "Grep" else ("path", "glob")
    for campo in campos:
        valor = str(entrada.get(campo, ""))
        if FICHERO_ENV.search(valor):
            return f"{campo} apunta a un fichero .env: {valor!r}"
    return None


def main() -> int:
    try:
        llamada = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0  # Entrada inesperada: no es un caso que este hook sepa juzgar.

    motivo = motivo_bloqueo(llamada.get("tool_name", ""), llamada.get("tool_input") or {})
    if motivo is None:
        return 0

    sys.stderr.reconfigure(encoding="utf-8")  # en Windows la consola no es UTF-8 por defecto
    print(
        f"Bloqueado por .claude/hooks/proteger_env.py: {motivo}. "
        "Los secretos de .env no se leen ni se modifican desde el agente. "
        "Si necesitas una variable nueva, documéntala en .env.example y pide al humano "
        "que la añada a su .env.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
