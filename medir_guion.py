"""Medidor del guion de defensa técnica y coherencia con la demo (Gate 3)."""

from __future__ import annotations

import sys
from pathlib import Path

RUTA_DEFENSA = Path("docs/defensa.md")


def main() -> int:
    if not RUTA_DEFENSA.exists():
        print("[FALLA] No existe docs/defensa.md")
        print("0 de 4 comprobaciones cumplidas")
        return 1

    txt = RUTA_DEFENSA.read_text(encoding="utf-8")
    palabras = len(txt.split())
    minutos_est = palabras / 130.0  # ritmo pausado + 2 min de demo en vivo

    checks = [
        ("Guion incluye las 4 partes (Problema, Arquitectura, Demostración, Riesgos)", all(k in txt for k in ("## 1.", "## 2.", "## 3.", "## 4."))),
        ("Extensión adecuada para defensa oral de 8 minutos (250–900 palabras)", 250 <= palabras <= 900),
        ("Incluye plan de respaldo ante falla de red o API", "respaldo" in txt.lower() and "simulado" in txt.lower()),
        ("Alineado con ensayo_demo.py y logs/consultas.jsonl", "ensayo_demo.py" in txt and "logs/consultas.jsonl" in txt),
    ]

    ok_count = 0
    for nombre, ok in checks:
        print(f"[{'OK' if ok else 'FALLA'}] {nombre}")
        if ok:
            ok_count += 1
    print(f"Palabras del guion: {palabras} (~{minutos_est:.1f} min lectura + demo)")
    print(f"{ok_count} de {len(checks)} comprobaciones cumplidas")
    return 0 if ok_count == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
