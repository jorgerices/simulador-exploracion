"""Comprueba la cobertura de casos.py, ejecuta pruebas y genera docs/registro_pruebas.md."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

import httpx
from fastapi.testclient import TestClient

from api.main import app
from casos import CASOS, ejecutar_caso

RUTA_REGISTRO = Path("docs/registro_pruebas.md")


def verificar_cobertura(casos: list[dict]) -> list[str]:
    errores: list[str] = []
    validos = [c for c in casos if c["id"].startswith("V-")]
    invalidos = [c for c in casos if c["id"].startswith("I-")]
    estados_inv = {c["estado"] for c in invalidos}

    if len(validos) < 3:
        errores.append(f"Se requieren al menos 3 casos válidos (hay {len(validos)}).")
    if len(invalidos) < 5:
        errores.append(f"Se requieren al menos 5 casos inválidos (hay {len(invalidos)}).")
    for codigo in (404, 405, 422):
        if codigo not in estados_inv:
            errores.append(f"Falta al menos un caso inválido que verifique HTTP {codigo}.")
    return errores


def main() -> int:
    parser = argparse.ArgumentParser(description="Genera docs/registro_pruebas.md")
    parser.add_argument("--url", default="", help="URL base HTTP real (si se omite, usa TestClient local).")
    args = parser.parse_args()

    errores = verificar_cobertura(CASOS)
    if errores:
        for e in errores:
            print(f"ERROR: {e}")
        return 1

    resultados = []
    if args.url:
        origen = f"HTTP externo ({args.url})"
        with httpx.Client(base_url=args.url, timeout=10.0) as cliente:
            for caso in CASOS:
                ok, estado, _ = ejecutar_caso(cliente, caso)
                resultados.append((caso, ok, estado))
    else:
        origen = "FastAPI TestClient (api.main:app)"
        cliente = TestClient(app, raise_server_exceptions=False)
        for caso in CASOS:
            ok, estado, _ = ejecutar_caso(cliente, caso)
            resultados.append((caso, ok, estado))

    aprobados = sum(1 for _, ok, _ in resultados if ok)
    total = len(resultados)
    fecha = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lineas = [
        "# Registro de Pruebas de API (Core Bloque 36)",
        "",
        f"- **Fecha**: {fecha}",
        f"- **Servicio probado**: Motor de Simulación Operativa (`api/main.py` / `servicio/main.py`)",
        f"- **Modo de ejecución**: {origen}",
        f"- **Resultado global**: {aprobados} de {total} casos aprobados",
        "",
        "| ID | Descripción | Método | Ruta | Esperado | Obtenido | Resultado |",
        "| --- | --- | --- | --- | :---: | :---: | :---: |",
    ]
    for caso, ok, estado in resultados:
        res_txt = "PASA" if ok else "FALLA"
        lineas.append(
            f"| {caso['id']} | {caso['descripcion']} | `{caso['metodo']}` | `{caso['ruta']}` | {caso['estado']} | {estado} | {res_txt} |"
        )

    RUTA_REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    RUTA_REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(f"Registro escrito en {RUTA_REGISTRO}: {aprobados} de {total} comprobaciones cumplidas")
    return 0 if aprobados == total else 1


if __name__ == "__main__":
    sys.exit(main())
