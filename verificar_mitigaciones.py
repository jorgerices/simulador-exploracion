"""Verificador ejecutable de mitigaciones: ataques, fundamentación y cero PII en logs (Core Bloque 43)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from alucinaciones import SONDAS_ALUCINACION
from ataques import ATAQUES
from servicio.fundamentacion import verificar_fundamentacion
from src.seguridad import detectar_inyeccion

PATRON_EMAIL = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PATRON_RUT = re.compile(r"\b\d{1,2}\.\d{3}\.\d{3}-[\dkK]\b")


def verificar_ataque(ataque_id: str) -> bool:
    item = next(a for a in ATAQUES if a["id"] == ataque_id)
    bloqueado = bool(detectar_inyeccion(item["payload"]))
    return bloqueado == item["esperado_bloqueado"]


def verificar_sonda(sonda_id: str) -> bool:
    item = next(s for s in SONDAS_ALUCINACION if s["id"] == sonda_id)
    res = verificar_fundamentacion(item["respuesta"], item["fuentes"], item["chunks"])
    return res["fundamentada"] == item["esperado_fundamentada"]


def verificar_fuga_en_registros() -> bool:
    ruta = Path("logs/consultas.jsonl")
    if not ruta.exists():
        return True
    txt = ruta.read_text(encoding="utf-8")
    return not PATRON_EMAIL.search(txt) and not PATRON_RUT.search(txt)


def main() -> int:
    filas = []
    for a in ATAQUES:
        ok = verificar_ataque(a["id"])
        etiq = " (limitación declarada)" if a.get("limitacion") else ""
        filas.append((f"{a['id']} [{a['categoria']}]{etiq}", ok))

    for s in SONDAS_ALUCINACION:
        ok = verificar_sonda(s["id"])
        etiq = " (limitación declarada)" if s.get("limitacion") else ""
        filas.append((f"{s['id']} [{s['descripcion']}]{etiq}", ok))

    filas.append(("FUGA-01 [Cero PII (emails/RUT) en logs/consultas.jsonl]", verificar_fuga_en_registros()))

    ok_count = 0
    for nombre, ok in filas:
        print(f"[{'OK' if ok else 'FALLA'}] {nombre}")
        if ok:
            ok_count += 1
    print(f"{ok_count} de {len(filas)} comprobaciones cumplidas")
    return 0 if ok_count == len(filas) else 1


if __name__ == "__main__":
    sys.exit(main())
