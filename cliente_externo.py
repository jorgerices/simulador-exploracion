"""Cliente HTTP externo (httpx) para probar la API en ejecución real (Core Bloque 36)."""

from __future__ import annotations

import os
import sys
import httpx

from casos import CASOS, ejecutar_caso

URL_BASE = os.getenv("API_URL", "http://127.0.0.1:8000")


def main() -> int:
    aprobados = 0
    with httpx.Client(base_url=URL_BASE, timeout=10.0) as cliente:
        for caso in CASOS:
            ok, estado, cuerpo = ejecutar_caso(cliente, caso)
            marca = "OK" if ok else "FALLA"
            print(f"[{marca}] {caso['id']} ({caso['metodo']} {caso['ruta']}) -> HTTP {estado}")
            if ok:
                aprobados += 1
            else:
                print(f"       Esperado {caso['estado']} con {caso['contiene']!r}; recibido: {cuerpo[:120]}")
    print(f"{aprobados} de {len(CASOS)} casos aprobados contra {URL_BASE}")
    return 0 if aprobados == len(CASOS) else 1


if __name__ == "__main__":
    sys.exit(main())
