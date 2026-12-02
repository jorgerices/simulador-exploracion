"""Script de verificación de entorno previo a la corrida final del Gate 2."""

from __future__ import annotations

import os
import sys
from importlib.metadata import PackageNotFoundError, version

PAQUETES = [
    "langchain-core",
    "langchain-chroma",
    "langchain-text-splitters",
    "langgraph",
    "python-dotenv",
    "pydantic",
    "pytest",
]
INDICE_DIR = "indice_gate2"


def main() -> None:
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except ImportError:
        pass

    modo = os.getenv("MODO_EJECUCION", "simulado")
    problemas: list[str] = []

    print("Python:", sys.version.split()[0])
    if sys.version_info < (3, 10):
        problemas.append("usar Python 3.10 o superior")

    for paquete in PAQUETES:
        try:
            print(f"{paquete}: {version(paquete)}")
        except PackageNotFoundError:
            print(f"{paquete}: NO instalado")
            problemas.append(f"instalar {paquete}")

    api_definida = bool(os.getenv("GEMINI_API_KEY"))
    print(f"GEMINI_API_KEY: {'definida' if api_definida else 'NO definida'} (modo={modo})")
    if modo == "gemini" and not api_definida:
        problemas.append("definir GEMINI_API_KEY en el archivo .env")

    if os.path.isdir(INDICE_DIR) and os.listdir(INDICE_DIR):
        print(f"indice en {INDICE_DIR}/: ok")
    else:
        print(f"indice en {INDICE_DIR}/: NO existe o está vacío (se creará al correr servicio_rag.py)")

    print()
    if problemas:
        print("Pendiente: " + "; ".join(problemas))
        sys.exit(1)

    print("Entorno listo para la corrida final del Gate 2.")


if __name__ == "__main__":
    main()
