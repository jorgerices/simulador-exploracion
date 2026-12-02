"""Chequeo preflight sin API del flujo RAG (Bloque 28 / Gate 2)."""

from __future__ import annotations

import os
from pathlib import Path


def preflight_check(
    persist_directory: str = "indice_gate2",
    gitignore_path: str = ".gitignore",
    corpus_dir: str = "data/corpus",
) -> list[str]:
    """Confirma, sin llamar a ninguna API, que lo básico del proyecto esté en orden."""
    problemas: list[str] = []

    if not os.path.isdir(corpus_dir) or not list(Path(corpus_dir).glob("*.md")):
        problemas.append(f"{corpus_dir}/ no existe o no contiene archivos .md del corpus")

    if not os.path.isdir(persist_directory) or not os.listdir(persist_directory):
        problemas.append(f"{persist_directory}/ no existe o está vacío: ¿ejecutaste servicio_rag.py?")

    if os.path.exists(gitignore_path):
        contenido = Path(gitignore_path).read_text(encoding="utf-8")
        nombre_carpeta = persist_directory.rstrip("/")
        if nombre_carpeta not in contenido:
            problemas.append(f"{persist_directory}/ no está excluido en {gitignore_path}")
        if ".env" not in contenido:
            problemas.append(f".env no está excluido en {gitignore_path}")
    else:
        problemas.append(f"No existe {gitignore_path} en este proyecto")

    return problemas


if __name__ == "__main__":
    hallazgos = preflight_check()
    if hallazgos:
        print("Preflight con problemas:")
        for h in hallazgos:
            print(" -", h)
    else:
        print("Preflight OK: corpus, índice persistido y .gitignore verificados.")
