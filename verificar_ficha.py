"""Verificador de secciones 1 a 3 de la Ficha de Diseño Funcional (Bloque 33/34)."""

from __future__ import annotations

import sys
from pathlib import Path

from ficha_datos import RUTA_FICHA, leer_ficha


def verificar(ruta: Path = RUTA_FICHA) -> list[str]:
    errores: list[str] = []
    if not ruta.exists():
        return [f"ERROR: no existe {ruta}"]

    ficha = leer_ficha(ruta)
    nums = [n for n, _ in ficha["secciones"]]
    for esperado in ("1", "2", "3", "4", "5"):
        if esperado not in nums:
            errores.append(f"ERROR: falta la seccion {esperado} en {ruta}")

    if len(ficha["rfs"]) < 3:
        errores.append("ERROR: se requieren al menos 3 requerimientos funcionales (RF).")
    if len(ficha["rnfs"]) < 2:
        errores.append("ERROR: se requieren al menos 2 requerimientos no funcionales (RNF).")

    diagrama = Path("docs/diagrama_arquitectura.png")
    if not diagrama.exists():
        errores.append(f"ERROR: falta el diagrama de arquitectura en {diagrama}")

    return errores


def main() -> int:
    errores = verificar()
    if errores:
        for e in errores:
            print(e)
        return 1
    print("OK: secciones base y diagrama de arquitectura verificados.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
