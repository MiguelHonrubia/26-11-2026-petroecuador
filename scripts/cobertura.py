"""Muestra la cobertura de los tests unitarios, de integración y total.

Uso:
    uv run python scripts/cobertura.py            # unitarios, integración y total
    uv run python scripts/cobertura.py unit       # solo unitarios
    uv run python scripts/cobertura.py integration
    uv run python scripts/cobertura.py --html     # además, informe navegable en htmlcov/

Termina con error si la cobertura total queda por debajo de MINIMO.
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

MINIMO = 80  # % de cobertura total exigida

RAIZ = Path(__file__).resolve().parent.parent
SUITES = {
    "unit": ("Unitarios", RAIZ / "tests" / "unit"),
    "integration": ("Integración", RAIZ / "tests" / "integration"),
}


def tiene_tests(carpeta: Path) -> bool:
    return carpeta.is_dir() and any(carpeta.rglob("test_*.py"))


def ejecutar(nombre: str, carpetas: list[Path], html: bool) -> float | None:
    """Lanza pytest con cobertura y devuelve el % total (None si los tests fallan)."""
    print(f"\n{'=' * 70}\n  {nombre}\n{'=' * 70}")
    with tempfile.TemporaryDirectory() as tmp:
        informe = Path(tmp) / "cobertura.json"
        comando = [
            sys.executable,
            "-m",
            "pytest",
            *map(str, carpetas),
            "-q",
            "--cov",
            "--cov-report=term-missing",
            f"--cov-report=json:{informe}",
        ]
        if html:
            comando.append("--cov-report=html")
        entorno = {**os.environ, "COVERAGE_FILE": str(Path(tmp) / ".coverage")}
        # Seguro: el comando es fijo (pytest del propio entorno) y solo recibe rutas del proyecto.
        resultado = subprocess.run(comando, cwd=RAIZ, env=entorno)  # noqa: S603
        if resultado.returncode != 0 or not informe.exists():
            return None
        return json.loads(informe.read_text())["totals"]["percent_covered"]


def main() -> int:
    args = sys.argv[1:]
    html = "--html" in args
    pedidas = [a for a in args if a != "--html"] or list(SUITES)

    desconocidas = [s for s in pedidas if s not in SUITES]
    if desconocidas:
        print(f"Suite desconocida: {', '.join(desconocidas)}. Usa: {', '.join(SUITES)}")
        return 2

    varias = len(pedidas) > 1
    resumen: list[tuple[str, str]] = []
    con_tests: list[Path] = []
    for clave in pedidas:
        nombre, carpeta = SUITES[clave]
        if not tiene_tests(carpeta):
            resumen.append((nombre, "sin tests"))
            continue
        con_tests.append(carpeta)
        # El informe HTML se genera sobre el total si hay varias suites.
        pct = ejecutar(nombre, [carpeta], html=html and not varias)
        resumen.append((nombre, "tests fallando" if pct is None else f"{pct:.1f} %"))

    total = None
    if varias and con_tests:
        total = ejecutar("Total", con_tests, html=html)
        resumen.append(("Total", "tests fallando" if total is None else f"{total:.1f} %"))

    print(f"\n{'=' * 70}\n  RESUMEN DE COBERTURA (mínimo total: {MINIMO} %)\n{'=' * 70}")
    for nombre, valor in resumen:
        print(f"  {nombre:<15} {valor}")
    if html:
        print("\n  Informe HTML: htmlcov/index.html")

    if total is not None and total < MINIMO:
        print(f"\n  ERROR: la cobertura total ({total:.1f} %) está por debajo del {MINIMO} %")
        return 1
    if any(v == "tests fallando" for _, v in resumen):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
