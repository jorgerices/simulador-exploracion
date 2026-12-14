"""Verificador ejecutable de la Matriz de Pruebas (Bloque 42/43)."""

from __future__ import annotations

import sys
from fastapi.testclient import TestClient

from api.main import app
from matriz_pruebas import MATRIZ_PRUEBAS


def main() -> int:
    cliente = TestClient(app, raise_server_exceptions=False)
    ok_count = 0
    for mp in MATRIZ_PRUEBAS:
        r = cliente.request(mp["metodo"], mp["ruta"], json=mp.get("json"))
        ok = r.status_code == mp["esperado"]
        print(f"[{'OK' if ok else 'FALLA'}] {mp['id']} ({mp['tipo']}): {mp['descripcion']} -> HTTP {r.status_code}")
        if ok:
            ok_count += 1
    print(f"{ok_count} de {len(MATRIZ_PRUEBAS)} comprobaciones cumplidas")
    return 0 if ok_count == len(MATRIZ_PRUEBAS) else 1


if __name__ == "__main__":
    sys.exit(main())
