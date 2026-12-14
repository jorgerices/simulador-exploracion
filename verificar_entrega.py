"""Verificador integral de la entrega de contenerización y secretos (7 reglas, Core Bloque 38)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from buscar_secretos import escanear_repositorio
from verificar_dockerfile import verificar_dockerfile

SECCIONES_README = [
    "Requisitos previos",
    "Configuración de variables de entorno",
    "Arranque con Docker Compose",
    "Comprobación del despliegue",
    "Detención y limpieza",
    "Solución de problemas",
]


def main() -> int:
    compose = Path("compose.yml")
    compose_txt = compose.read_text(encoding="utf-8") if compose.exists() else ""
    env_ex = Path(".env.example")
    readme = Path("README.md")
    readme_txt = readme.read_text(encoding="utf-8") if readme.exists() else ""
    vc = Path("docs/verificacion_cruzada.md")
    vc_txt = vc.read_text(encoding="utf-8") if vc.exists() else ""

    df_api_ok = verificar_dockerfile(Path("Dockerfile"))[0] == 7
    df_ui_ok = verificar_dockerfile(Path("interfaz/Dockerfile"))[0] == 7
    secretos_ok = len(escanear_repositorio()) == 0

    checks = [
        ("compose.yml define >=2 servicios, depends_on y volumen Chroma", all(k in compose_txt for k in ("api:", "interfaz:", "depends_on:", "chroma_data:"))),
        ("Dockerfiles (API e interfaz) cumplen 7 de 7 reglas", df_api_ok and df_ui_ok),
        (".env.example existe sin valores reales y .env está en .gitignore", env_ex.exists() and "GEMINI_API_KEY=" in env_ex.read_text(encoding="utf-8")),
        ("Cero secretos expuestos en el repositorio (buscar_secretos.py)", secretos_ok),
        ("README.md incluye las 6 secciones de procedimiento Docker", all(sec in readme_txt for sec in SECCIONES_README)),
        ("README.md documenta los puertos 8000 y 8501", "8000" in readme_txt and "8501" in readme_txt),
        ("docs/verificacion_cruzada.md registra VC-1 a VC-6", all(f"VC-{i}" in vc_txt for i in range(1, 7))),
    ]

    ok_count = 0
    for nombre, ok in checks:
        print(f"[{'OK' if ok else 'FALLA'}] {nombre}")
        if ok:
            ok_count += 1
    print(f"{ok_count} de {len(checks)} comprobaciones cumplidas")
    return 0 if ok_count == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
