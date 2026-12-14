"""Verificador de ejecución end-to-end (5 comprobaciones, Core Bloque 41)."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import httpx
from fastapi.testclient import TestClient

from api.main import app
from escenarios import ESCENARIOS_E2E


def ejecutar_verificacion(url_base: str = "") -> tuple[int, int, list[str]]:
    mensajes: list[str] = []
    ok_count = 0

    if url_base:
        cliente = httpx.Client(base_url=url_base, timeout=10.0)
        cerrar = True
    else:
        cliente = TestClient(app, raise_server_exceptions=False)
        cerrar = False

    try:
        # 1. Salud
        r_salud = cliente.get("/salud")
        salud_ok = r_salud.status_code == 200 and r_salud.json().get("estado") == "ok"
        mensajes.append(f"[{'OK' if salud_ok else 'FALLA'}] Servicio activo y /salud en 200")
        if salud_ok:
            ok_count += 1

        # 2..5 Escenarios E2E
        for esc in ESCENARIOS_E2E:
            r = cliente.request(esc["metodo"], esc["ruta"], json=esc.get("json"))
            paso_ok = r.status_code == esc["esperado_http"] and esc["validar"](r.json())
            mensajes.append(f"[{'OK' if paso_ok else 'FALLA'}] {esc['id']}: {esc['nombre']}")
            if paso_ok:
                ok_count += 1
    finally:
        if cerrar:
            cliente.close()

    return ok_count, 1 + len(ESCENARIOS_E2E), mensajes


def main() -> int:
    url = os.getenv("E2E_URL", "")
    ok, total, mensajes = ejecutar_verificacion(url)
    for m in mensajes:
        print(m)
    print(f"{ok} de {total} comprobaciones cumplidas")
    return 0 if ok == total else 1


if __name__ == "__main__":
    sys.exit(main())
