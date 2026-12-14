"""Verificador cruzado de decisiones de arquitectura y limitaciones (7 reglas, Core Bloque 45)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from alucinaciones import SONDAS_ALUCINACION
from ataques import ATAQUES
from matriz_pruebas import MATRIZ_PRUEBAS
from riesgos import RIESGOS
from transferencia import OBSERVACIONES_TRANSFERENCIA

RUTA_DECISIONES = Path("docs/decisiones.md")
RUTA_LIMITACIONES = Path("docs/limitaciones.md")
RUTA_README = Path("README.md")


def leer_limitaciones(ruta: Path = RUTA_LIMITACIONES) -> list[dict]:
    if not ruta.exists():
        return []
    filas = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea.startswith("|") or linea.startswith("| ID ") or linea.startswith("| ---"):
            continue
        celdas = [c.strip() for c in linea.strip("|").split("|")]
        if len(celdas) == 6 and celdas[0].startswith("LIM-"):
            filas.append(
                {
                    "id": celdas[0],
                    "limitacion": celdas[1],
                    "riesgo": celdas[2],
                    "origen": celdas[3],
                    "impacto": celdas[4],
                    "plan": celdas[5],
                }
            )
    return filas


def main() -> int:
    dec_txt = RUTA_DECISIONES.read_text(encoding="utf-8") if RUTA_DECISIONES.exists() else ""
    readme_txt = RUTA_README.read_text(encoding="utf-8") if RUTA_README.exists() else ""
    lims = leer_limitaciones()

    adrs = re.findall(r"^##\s+(ADR-\d+):", dec_txt, flags=re.M)
    r1_ok = len(adrs) >= 5
    r2_ok = all(
        all(k in bloque for k in ("Contexto", "Decisión", "Alternativas descartadas", "Costo"))
        for bloque in dec_txt.split("## ADR-")[1:]
    )

    riesgos_ids = {r["id"] for r in RIESGOS}
    r3_ok = len(lims) >= 5 and all(l["riesgo"] in riesgos_ids for l in lims)

    origenes_codigo = (
        {f"ataques:{a['id']}" for a in ATAQUES if a.get("limitacion")}
        | {f"alucinaciones:{s['id']}" for s in SONDAS_ALUCINACION if s.get("limitacion")}
        | {f"matriz:{m['id']}" for m in MATRIZ_PRUEBAS if m.get("limitacion")}
        | {f"transferencia:{t['id']}" for t in OBSERVACIONES_TRANSFERENCIA if t.get("limitacion")}
    )
    origenes_doc = {l["origen"] for l in lims}
    r4_ok = origenes_codigo.issubset(origenes_doc)

    # Cada limitación registrada está respaldada por su riesgo en riesgos.py
    riesgo_a_lims = {r["id"]: set(r.get("limitaciones", [])) for r in RIESGOS}
    r5_ok = all(l["origen"] in riesgo_a_lims.get(l["riesgo"], set()) for l in lims)

    r6_ok = "docs/decisiones.md" in readme_txt and "docs/limitaciones.md" in readme_txt
    r7_ok = Path("docs/endpoints.md").exists() and "docs/endpoints.md" in readme_txt

    checks = [
        ("DEC-1: Al menos 5 decisiones (ADR) registradas en docs/decisiones.md", r1_ok),
        ("DEC-2: Cada ADR incluye Contexto, Decisión, Alternativas y Costo/Trade-off", r2_ok),
        ("DEC-3: Cada limitación en docs/limitaciones.md referencia un riesgo válido", r3_ok),
        ("DEC-4: Todas las limitaciones declaradas en código figuran en docs/limitaciones.md", r4_ok),
        ("DEC-5: Coherencia cruzada entre docs/limitaciones.md y riesgos.py", r5_ok),
        ("DEC-6: README.md enlaza docs/decisiones.md y docs/limitaciones.md", r6_ok),
        ("DEC-7: docs/endpoints.md existe y está referenciado en README.md", r7_ok),
    ]

    ok_count = 0
    for nombre, ok in checks:
        print(f"[{'OK' if ok else 'FALLA'}] {nombre}")
        if ok:
            ok_count += 1
    print(f"{ok_count} de {len(checks)} comprobaciones cumplidas")
    return 0 if ok_count == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
