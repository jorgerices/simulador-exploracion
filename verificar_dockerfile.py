"""Verificador estático de buenas prácticas en Dockerfile (7 reglas, Core Bloque 38)."""

from __future__ import annotations

import re
import sys
from pathlib import Path


def verificar_dockerfile(ruta: Path) -> tuple[int, int, list[str]]:
    if not ruta.exists():
        return 0, 7, [f"[FALLA] No existe {ruta}"]

    texto = ruta.read_text(encoding="utf-8")
    checks = [
        ("Imagen base con versión fija (sin :latest)", bool(re.search(r"^FROM\s+[^\s:]+:[0-9][^\s]*", texto, re.M)) and ":latest" not in texto),
        ("Define WORKDIR explícito", bool(re.search(r"^WORKDIR\s+/", texto, re.M))),
        ("Instala dependencias sin caché (--no-cache-dir)", "--no-cache-dir" in texto),
        ("Usa usuario no-root (USER)", bool(re.search(r"^USER\s+(?!root\b)\w+", texto, re.M))),
        ("Declara puerto explícito (EXPOSE)", bool(re.search(r"^EXPOSE\s+\d+", texto, re.M))),
        ("Incluye HEALTHCHECK", "HEALTHCHECK" in texto),
        ("Sin secretos ni copia de .env en la imagen", not re.search(r"COPY\s+.*\.env\b|GEMINI_API_KEY\s*=\s*\S+", texto)),
    ]

    ok_count = 0
    mensajes = []
    for nombre, ok in checks:
        if ok:
            ok_count += 1
            mensajes.append(f"[OK] {nombre}")
        else:
            mensajes.append(f"[FALLA] {nombre}")
    return ok_count, len(checks), mensajes


def main() -> int:
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("Dockerfile")
    ok, total, mensajes = verificar_dockerfile(ruta)
    for m in mensajes:
        print(m)
    print(f"{ok} de {total} comprobaciones cumplidas ({ruta})")
    return 0 if ok == total else 1


if __name__ == "__main__":
    sys.exit(main())
