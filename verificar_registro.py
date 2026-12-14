"""Verificador de coherencia del registro de ejecución (6 comprobaciones, Core Bloque 41)."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

RUTA_REGISTRO = Path("docs/registro_ejecucion.md")
RUTA_RESPALDOS = Path("docs/respaldos.md")
RUTA_BITACORA = Path("docs/bitacora_ajustes.md")
RUTA_LOGS = Path("logs/consultas.jsonl")


def main() -> int:
    if not RUTA_REGISTRO.exists():
        print("[FALLA] No existe docs/registro_ejecucion.md")
        print("0 de 6 comprobaciones cumplidas")
        return 1

    txt = RUTA_REGISTRO.read_text(encoding="utf-8")

    # 1. Zona automática presente
    zona_ok = "<!-- ZONA_AUTOMATICA_INICIO -->" in txt and "<!-- ZONA_AUTOMATICA_FIN -->" in txt

    # 2. Commit válido en el historial Git
    m_commit = re.search(r"Commit verificado\*\*:\s*`([0-9a-f]{6,40})`", txt)
    commit_ok = False
    if m_commit:
        res = subprocess.run(["git", "cat-file", "-t", m_commit.group(1)], capture_output=True, text=True)
        commit_ok = res.returncode == 0 and res.stdout.strip() == "commit"

    # 3. Escenarios aprobados al 100%
    m_esc = re.search(r"Escenarios aprobados\*\*:\s*(\d+)\s+de\s+(\d+)", txt)
    esc_ok = bool(m_esc and int(m_esc.group(1)) == int(m_esc.group(2)) and int(m_esc.group(2)) >= 4)

    # 4. Tres secciones manuales presentes y con contenido sustantivo
    secciones_ok = True
    for titulo in ("## Qué se observó", "## Qué no se probó", "## Siguiente paso"):
        if titulo not in txt:
            secciones_ok = False
            break
        bloque = txt.split(titulo, 1)[1].split("\n## ", 1)[0].strip()
        if len(bloque) < 40:
            secciones_ok = False
            break

    # 5. Si se usó respaldo simulado, docs/respaldos.md existe y lo declara
    uso_simulado = "simulado" in txt
    respaldo_ok = (not uso_simulado) or (
        RUTA_RESPALDOS.exists() and "MODO_EJECUCION=simulado" in RUTA_RESPALDOS.read_text(encoding="utf-8")
    )

    # 6. Bitácora y logs JSONL válidos (R12)
    logs_ok = False
    if RUTA_BITACORA.exists() and RUTA_LOGS.exists():
        lineas = [l for l in RUTA_LOGS.read_text(encoding="utf-8").splitlines() if l.strip()]
        if lineas:
            ultimo = json.loads(lineas[-1])
            campos = {"fecha", "pregunta", "latencia_etapas_ms", "tokens_entrada", "tokens_salida", "costo_estimado_usd"}
            logs_ok = campos.issubset(ultimo.keys())

    checks = [
        ("Zona automática delimitada en docs/registro_ejecucion.md", zona_ok),
        ("Commit registrado existe en el historial Git", commit_ok),
        ("100 % de los escenarios E2E aprobados", esc_ok),
        ("Tres secciones manuales completas (qué se observó, qué no se probó, siguiente paso)", secciones_ok),
        ("Componente de respaldo declarado en docs/respaldos.md", respaldo_ok),
        ("Bitácora de ajustes y observabilidad logs/consultas.jsonl (R12) verificados", logs_ok),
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
