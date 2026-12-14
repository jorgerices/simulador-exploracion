"""Verificador completo de la Ficha de Diseño Funcional y Revisión de Alcance (Core Bloque 34)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from ficha_datos import leer_ficha
from verificar_ficha import verificar

REVISION = Path("docs/revision_alcance.md")


def verificar_pendientes(ficha: dict) -> list[str]:
    errores: list[str] = []
    for marca in ("PENDIENTE", "TODO", "[TBD]", "por definir"):
        if marca.lower() in ficha["texto"].lower():
            errores.append(f"ERROR: la ficha aun contiene marca pendiente '{marca}'.")
    return errores


def verificar_criterios(ficha: dict) -> list[str]:
    errores: list[str] = []
    impresc = [rf[0] for rf in ficha["rfs"] if rf[1] == "imprescindible"]
    rnfs = [r[0] for r in ficha["rnfs"]]
    cubiertos = {ca[1] for ca in ficha["criterios"]}

    for req in impresc + rnfs:
        if req not in cubiertos:
            errores.append(f"ERROR: el requerimiento obligatorio {req} no tiene criterio de aceptacion (CA).")

    if len(ficha["criterios"]) < 5:
        errores.append("ERROR: deben definirse al menos 5 criterios de aceptacion verificables.")

    return errores


def verificar_plan(ficha: dict) -> list[str]:
    errores: list[str] = []
    hitos = ficha["hitos"]
    if not (3 <= len(hitos) <= 6):
        errores.append(f"ERROR: el plan debe tener entre 3 y 6 hitos (tiene {len(hitos)}).")

    horas_plan = sum(h["horas"] for h in hitos)
    horas_posibles = ficha["horas_disponibles"] - ficha["margen_imprevistos"]
    if horas_posibles <= 0:
        errores.append("ERROR: las horas disponibles menos margen deben ser positivas.")
    elif horas_plan > horas_posibles:
        errores.append(f"ERROR: las horas planificadas ({horas_plan} h) superan el tope ({horas_posibles} h).")

    cas_ids = {ca[0] for ca in ficha["criterios"]}
    cas_hitos = {ca for h in hitos for ca in h["comprueba"]}
    for ca in sorted(cas_ids - cas_hitos):
        errores.append(f"ERROR: el criterio {ca} no es comprobado por ningun hito.")

    return errores


def verificar_revision(ruta: Path = REVISION) -> list[str]:
    errores: list[str] = []
    if not ruta.exists():
        return [f"ERROR: no existe {ruta}"]

    lineas = ruta.read_text(encoding="utf-8").splitlines()
    if not any(l.startswith("Revisor:") for l in lineas):
        errores.append("ERROR: falta linea 'Revisor:' en docs/revision_alcance.md")
    if not any(l.startswith("Fecha:") for l in lineas):
        errores.append("ERROR: falta linea 'Fecha:' en docs/revision_alcance.md")

    hallazgos = [i for i, l in enumerate(lineas) if re.match(r"^- Hallazgo \d+", l)]
    if len(hallazgos) < 2:
        errores.append("ERROR: la revision debe registrar al menos 2 hallazgos.")

    for idx in hallazgos:
        if idx + 1 >= len(lineas) or not re.match(
            r"^  Decisión:\s+(aceptado|rechazado|aplazado)\b", lineas[idx + 1]
        ):
            errores.append(
                f"ERROR: cada hallazgo necesita su linea '  Decisión: aceptado|rechazado|aplazado' (linea {idx + 1})."
            )
    return errores


def main() -> int:
    comprobaciones = [
        ("Secciones base y diagrama", verificar()),
    ]
    ficha = leer_ficha()
    comprobaciones.extend([
        ("Sin marcas pendientes", verificar_pendientes(ficha)),
        ("Criterios de aceptacion", verificar_criterios(ficha)),
        ("Plan de construccion por hitos", verificar_plan(ficha)),
        ("Revision cruzada de alcance", verificar_revision()),
    ])

    cumplidas = 0
    for nombre, errores in comprobaciones:
        if not errores:
            cumplidas += 1
            print(f"[OK] {nombre}")
        else:
            print(f"[FALLA] {nombre}")
            for e in errores:
                print(f"  - {e}")

    total = len(comprobaciones)
    print(f"{cumplidas} de {total} comprobaciones cumplidas")
    return 0 if cumplidas == total else 1


if __name__ == "__main__":
    sys.exit(main())
