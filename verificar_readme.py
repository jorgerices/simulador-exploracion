"""Verificador de completitud y enlaces reales del README técnico (8 reglas, Bloque 44/45)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

RUTA_README = Path("README.md")


def main() -> int:
    if not RUTA_README.exists():
        print("[FALLA] No existe README.md")
        print("0 de 8 comprobaciones cumplidas")
        return 1

    txt = RUTA_README.read_text(encoding="utf-8")

    # Verificar que los archivos locales mencionados en `docs/...` existan
    refs_docs = sorted(set(re.findall(r"docs/[a-zA-Z0-9_\-]+\.(?:md|png)", txt)))
    faltantes = [r for r in refs_docs if not Path(r).exists()]

    checks = [
        ("README-1: Incluye sección de Requisitos previos e instalación", "Requisitos previos" in txt),
        ("README-2: Incluye Configuración de variables de entorno (.env.example)", ".env.example" in txt and "Configuración de variables de entorno" in txt),
        ("README-3: Documenta Arranque con Docker Compose y puertos 8000/8501", "docker compose up" in txt and "8000" in txt and "8501" in txt),
        ("README-4: Incluye Comprobación del despliegue y ejecución de pruebas", "Comprobación del despliegue" in txt and "pytest" in txt),
        ("README-5: Incluye Detención y limpieza y Solución de problemas", "Detención y limpieza" in txt and "Solución de problemas" in txt),
        ("README-6: Referencia arquitectura, decisiones, limitaciones y riesgos", all(p in txt for p in ("docs/decisiones.md", "docs/limitaciones.md", "docs/matriz_riesgos.md", "docs/endpoints.md"))),
        ("README-7: Todos los archivos docs/* citados existen en el repositorio", len(refs_docs) >= 4 and len(faltantes) == 0),
        ("README-8: Documenta observabilidad JSONL (logs/consultas.jsonl)", "logs/consultas.jsonl" in txt),
    ]

    ok_count = 0
    for nombre, ok in checks:
        print(f"[{'OK' if ok else 'FALLA'}] {nombre}")
        if ok:
            ok_count += 1
    if faltantes:
        print(f"  Archivos citados faltantes: {faltantes}")
    print(f"{ok_count} de {len(checks)} comprobaciones cumplidas")
    return 0 if ok_count == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
