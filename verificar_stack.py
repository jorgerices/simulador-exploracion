"""Verificador del despliegue en vivo con Docker Compose (7 comprobaciones, Core Bloque 38)."""

from __future__ import annotations

import os
import subprocess
import sys
import httpx

from casos import CASOS, ejecutar_caso

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
UI_URL = os.getenv("UI_URL", "http://127.0.0.1:8501")


def main() -> int:
    checks: list[tuple[str, bool]] = []

    cfg = subprocess.run(["docker", "compose", "config"], capture_output=True, text=True)
    checks.append(("docker compose config válido", cfg.returncode == 0))

    ps = subprocess.run(["docker", "compose", "ps"], capture_output=True, text=True)
    checks.append(("Contenedores activos en docker compose ps", ps.returncode == 0 and "api" in ps.stdout))

    salud_ok = False
    docs_ok = False
    casos_ok = False
    ui_ok = False
    log_ok = False

    try:
        r_salud = httpx.get(f"{API_URL}/salud", timeout=5.0)
        salud_ok = r_salud.status_code == 200 and r_salud.json().get("estado") == "ok"

        r_docs = httpx.get(f"{API_URL}/docs", timeout=5.0)
        docs_ok = r_docs.status_code == 200

        with httpx.Client(base_url=API_URL, timeout=10.0) as cliente:
            casos_ok = all(ejecutar_caso(cliente, c)[0] for c in CASOS)

        r_ui = httpx.get(f"{UI_URL}/_stcore/health", timeout=5.0)
        ui_ok = r_ui.status_code == 200
    except Exception:
        pass

    from pathlib import Path
    log_ok = Path("logs/consultas.jsonl").exists() and Path("logs/consultas.jsonl").stat().st_size > 0

    checks.extend([
        ("API responde 200 en /salud", salud_ok),
        ("Documentación Swagger disponible en /docs", docs_ok),
        ("Tabla completa de casos (casos.py) aprobada", casos_ok),
        ("Interfaz Streamlit responde en puerto 8501", ui_ok),
        ("Registro de observabilidad logs/consultas.jsonl activo", log_ok),
    ])

    ok_count = 0
    for nombre, ok in checks:
        print(f"[{'OK' if ok else 'FALLA'}] {nombre}")
        if ok:
            ok_count += 1
    print(f"{ok_count} de {len(checks)} comprobaciones cumplidas")
    return 0 if ok_count == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
