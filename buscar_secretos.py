"""Detector de secretos expuestos en el repositorio y verificación de .gitignore (Core Bloque 38 / R10)."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

PATRONES_SECRETO = [
    ("Google API Key", r"AIza[0-9A-Za-z\-_]{35}"),
    ("OpenAI Key", r"sk-[A-Za-z0-9]{20,}"),
    ("Token privado PEM", r"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----"),
]

EXCLUIR_DIRS = {".git", ".venv", "venv", "__pycache__", "indice_gate2", "indice_gate2_test", "downloads"}


def escanear_repositorio(raiz: Path = Path(".")) -> list[str]:
    hallazgos: list[str] = []

    # 1. Verificar que .env esté en .gitignore
    gitignore = raiz / ".gitignore"
    if not gitignore.exists() or not any(l.strip() == ".env" for l in gitignore.read_text(encoding="utf-8").splitlines()):
        hallazgos.append("ERROR: '.env' no figura en .gitignore.")

    # 2. Verificar que .env no esté rastreado por Git
    res = subprocess.run(["git", "ls-files", ".env"], cwd=raiz, capture_output=True, text=True)
    if res.stdout.strip():
        hallazgos.append("ERROR: el archivo '.env' está rastreado en Git.")

    # 3. Escanear archivos de texto del repositorio
    for path in raiz.rglob("*"):
        if any(part in EXCLUIR_DIRS for part in path.parts):
            continue
        if not path.is_file() or path.name == ".env" or path.suffix in {".png", ".jpg", ".pdf", ".zip", ".db", ".pyc"}:
            continue
        try:
            contenido = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for nombre, patron in PATRONES_SECRETO:
            if re.search(patron, contenido):
                hallazgos.append(f"SECRETO DETECTADO ({nombre}) en {path}")

    return hallazgos


def main() -> int:
    hallazgos = escanear_repositorio()
    if hallazgos:
        for h in hallazgos:
            print(f"[FALLA] {h}")
        print(f"0 de 1 comprobaciones cumplidas ({len(hallazgos)} hallazgos)")
        return 1
    print("[OK] Cero secretos expuestos y .env protegido en .gitignore.")
    print("1 de 1 comprobaciones cumplidas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
