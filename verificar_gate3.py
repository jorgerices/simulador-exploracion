"""Verificador maestro del Gate 3: ejecuta todos los verificadores, calcula puntaje y genera docs/gate3.md."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from rubrica_gate3 import CRITERIOS_GATE3, REQUERIMIENTOS_PAUTA_R1_R13

PY = sys.executable

FUENTES: dict[str, tuple[list[str], bool]] = {
    "ficha": ([PY, "verificar_ficha_completa.py"], False),
    "decisiones": ([PY, "verificar_decisiones.py"], False),
    "servicio": ([PY, "verificar_servicio.py"], False),
    "dockerfile": ([PY, "verificar_dockerfile.py"], False),
    "compose": ([PY, "verificar_entrega.py"], False),
    "matriz": ([PY, "verificar_matriz.py"], False),
    "mitigaciones": ([PY, "verificar_mitigaciones.py"], False),
    "riesgos": ([PY, "verificar_riesgos.py"], False),
    "readme": ([PY, "verificar_readme.py"], False),
    "transferencia": ([PY, "verificar_transferencia.py"], False),
    "guion": ([PY, "medir_guion.py"], False),
    "demo": ([PY, "ensayo_demo.py"], False),
    "ejecucion": ([PY, "verificar_ejecucion.py"], False),
    "registro": ([PY, "verificar_registro.py"], False),
    "stack": ([PY, "verificar_stack.py"], True),
}


def parsear_ratio(salida: str, rc: int) -> tuple[int, int]:
    matches = re.findall(r"(\d+)\s+de\s+(\d+)\s+(?:comprobaciones cumplidas|pasos OK)", salida)
    if matches:
        c, t = matches[-1]
        return int(c), int(t)
    return (1, 1) if rc == 0 else (0, 1)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verificador maestro del Gate 3 / Capstone")
    parser.add_argument("--con-docker", action="store_true", help="Incluye verificación del stack Docker en vivo.")
    parser.add_argument("--escribir", action="store_true", help="Escribe el informe en docs/gate3.md.")
    args = parser.parse_args()

    resultados: dict[str, dict] = {}
    for nombre, (cmd, requiere_docker) in FUENTES.items():
        if requiere_docker and not args.con_docker:
            resultados[nombre] = {"ejecutado": False, "ok": False, "cumplidas": 0, "total": 0}
            continue
        proc = subprocess.run(cmd, capture_output=True, text=True)
        salida = (proc.stdout or "") + "\n" + (proc.stderr or "")
        c, t = parsear_ratio(salida, proc.returncode)
        resultados[nombre] = {"ejecutado": True, "ok": proc.returncode == 0, "cumplidas": c, "total": t}

    filas_criterios = []
    puntos_totales = 0.0
    pendientes_docker = False

    for crit in CRITERIOS_GATE3:
        pesos_fuente = crit["peso"] / len(crit["fuentes"])
        pts = 0.0
        evidencias = []
        for f in crit["fuentes"]:
            r = resultados[f]
            if not r["ejecutado"]:
                pendientes_docker = True
                evidencias.append(f"{f}: pendiente (--con-docker)")
            else:
                ratio = (r["cumplidas"] / r["total"]) if r["total"] else 0.0
                pts += pesos_fuente * ratio
                evidencias.append(f"{f}: {r['cumplidas']}/{r['total']}")
        puntos_totales += pts
        filas_criterios.append((crit["id"], crit["nombre"], crit["peso"], round(pts, 1), ", ".join(evidencias)))

    estado_global = (
        "PROVISIONAL (ejecutar con --con-docker en equipo con Docker Desktop)"
        if pendientes_docker
        else ("APRUEBA" if puntos_totales >= 85.0 else "REQUIERE AJUSTES")
    )

    print("=== Resultado Verificador Gate 3 ===")
    for cid, nom, peso, pts, ev in filas_criterios:
        print(f"  {cid} ({pts}/{peso} pts) {nom} -> {ev}")
    print(f"Puntaje calculado: {puntos_totales:.1f} / 100.0 | Veredicto: {estado_global}")

    if args.escribir:
        fecha = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        lineas = [
            "# Informe de Verificación — Gate 3 / Capstone",
            "",
            f"- **Fecha**: {fecha}",
            f"- **Modo**: `{'con Docker' if args.con_docker else 'local sin Docker (provisional)'}`",
            f"- **Puntaje calculado**: **{puntos_totales:.1f} / 100.0**",
            f"- **Veredicto**: **{estado_global}**",
            "",
            "## Criterios de Rúbrica (100 puntos)",
            "",
            "| ID | Criterio | Peso | Puntos | Evidencia |",
            "| :---: | --- | :---: | :---: | --- |",
        ]
        for cid, nom, peso, pts, ev in filas_criterios:
            lineas.append(f"| {cid} | {nom} | {peso} | {pts} | {ev} |")

        lineas.extend([
            "",
            "## Trazabilidad con Pauta de Proyecto Final (R1–R13)",
            "",
            "| ID | Requerimiento | Evidencia en repositorio |",
            "| :---: | --- | --- |",
        ])
        for rid, desc, ev in REQUERIMIENTOS_PAUTA_R1_R13:
            lineas.append(f"| {rid} | {desc} | `{ev}` |")

        Path("docs/gate3.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
        print("Informe guardado en docs/gate3.md")

    fallos_ejecutados = [k for k, v in resultados.items() if v["ejecutado"] and not v["ok"]]
    return 0 if not fallos_ejecutados else 1


if __name__ == "__main__":
    sys.exit(main())
