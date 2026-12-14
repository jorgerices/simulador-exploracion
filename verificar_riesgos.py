"""Verificador ejecutable de la Matriz de Riesgos (6 reglas, Core Bloque 43)."""

from __future__ import annotations

import sys
from pathlib import Path
from fastapi.testclient import TestClient

from alucinaciones import SONDAS_ALUCINACION
from api.main import app
from ataques import ATAQUES
from buscar_secretos import escanear_repositorio
from matriz_pruebas import MATRIZ_PRUEBAS
from riesgos import RIESGOS, puntaje_inicial, puntaje_residual
from verificar_mitigaciones import verificar_ataque, verificar_fuga_en_registros, verificar_sonda


def resolver_evidencia(evidencia: str) -> bool:
    tipo, nombre = evidencia.split(":", 1)
    if tipo == "ataque":
        return verificar_ataque(nombre)
    if tipo == "sonda":
        return verificar_sonda(nombre)
    if tipo == "secretos":
        return len(escanear_repositorio()) == 0
    if tipo == "fuga":
        return verificar_fuga_en_registros()
    if tipo == "matriz":
        mp = next(m for m in MATRIZ_PRUEBAS if m["id"] == nombre)
        cliente = TestClient(app, raise_server_exceptions=False)
        r = cliente.request(mp["metodo"], mp["ruta"], json=mp.get("json"))
        return r.status_code == mp["esperado"]
    raise ValueError(f"Tipo de evidencia desconocido: {tipo}")


def main() -> int:
    # 1. Completitud de campos
    campos_req = {"id", "riesgo", "prob_inicial", "imp_inicial", "mitigacion", "prob_residual", "imp_residual", "evidencia"}
    r1_ok = len(RIESGOS) >= 5 and all(campos_req.issubset(r.keys()) for r in RIESGOS)

    # 2. Reducción efectiva del riesgo tras mitigar
    r2_ok = all(puntaje_residual(r) < puntaje_inicial(r) for r in RIESGOS)

    # 3. Cada evidencia se ejecuta y pasa
    evidencias_fallidas = [r["id"] for r in RIESGOS if not resolver_evidencia(r["evidencia"])]
    r3_ok = len(evidencias_fallidas) == 0

    # 4. Todas las limitaciones declaradas en código (ataques, alucinaciones, matriz) están reconocidas en RIESGOS
    lims_codigo = (
        {f"ataques:{a['id']}" for a in ATAQUES if a.get("limitacion")}
        | {f"alucinaciones:{s['id']}" for s in SONDAS_ALUCINACION if s.get("limitacion")}
        | {f"matriz:{m['id']}" for m in MATRIZ_PRUEBAS if m.get("limitacion")}
    )
    lims_matriz = {l for r in RIESGOS for l in r.get("limitaciones", [])}
    r4_ok = lims_codigo.issubset(lims_matriz)

    # 5. Documento docs/matriz_riesgos.md existe y contiene todos los IDs
    doc = Path("docs/matriz_riesgos.md")
    doc_txt = doc.read_text(encoding="utf-8") if doc.exists() else ""
    r5_ok = doc.exists() and all(r["id"] in doc_txt for r in RIESGOS)

    # 6. Cero secretos y cero PII en logs
    r6_ok = len(escanear_repositorio()) == 0 and verificar_fuga_en_registros()

    checks = [
        ("RIE-1: Matriz completa (>=5 riesgos con campos obligatorios)", r1_ok),
        ("RIE-2: Todo riesgo mitigado reduce su puntaje residual", r2_ok),
        ("RIE-3: Evidencia ejecutable en verde para todos los riesgos", r3_ok),
        ("RIE-4: Limitaciones de código reconocidas en la Matriz de Riesgos", r4_ok),
        ("RIE-5: docs/matriz_riesgos.md sincronizado con riesgos.py", r5_ok),
        ("RIE-6: Sin secretos expuestos ni PII en logs/consultas.jsonl", r6_ok),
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
