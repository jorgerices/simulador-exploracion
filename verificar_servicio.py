"""Verificador rápido del servicio FastAPI y su tabla de casos (usado también en Gate 3)."""

from __future__ import annotations

import sys
from fastapi.testclient import TestClient

from api.main import app
from casos import CASOS, ejecutar_caso
from registrar_pruebas import verificar_cobertura


def main() -> int:
    errores = verificar_cobertura(CASOS)
    if errores:
        for e in errores:
            print(f"[FALLA] {e}")
        print(f"0 de {len(CASOS)} comprobaciones cumplidas")
        return 1

    cliente = TestClient(app, raise_server_exceptions=False)
    ok_count = 0
    for caso in CASOS:
        ok, estado, _ = ejecutar_caso(cliente, caso)
        if ok:
            ok_count += 1
        else:
            print(f"[FALLA] {caso['id']} -> HTTP {estado}")
    print(f"{ok_count} de {len(CASOS)} comprobaciones cumplidas")
    return 0 if ok_count == len(CASOS) else 1


if __name__ == "__main__":
    sys.exit(main())
