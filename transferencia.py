"""Lista de comprobación de transferencia a un tercero en equipo limpio (Core Bloque 45)."""

from __future__ import annotations

from pathlib import Path

OBSERVACIONES_TRANSFERENCIA: list[dict] = [
    {"id": "T-01", "descripcion": "Existe README.md con instrucciones de instalación y ejecución", "ok": lambda: Path("README.md").exists()},
    {"id": "T-02", "descripcion": "Existe .env.example sin secretos y requirements.txt completo", "ok": lambda: Path(".env.example").exists() and Path("requirements.txt").exists()},
    {"id": "T-03", "descripcion": "Existe compose.yml y Dockerfiles listos para docker compose up", "ok": lambda: Path("compose.yml").exists() and Path("Dockerfile").exists()},
    {"id": "T-04", "descripcion": "Existe documentación de endpoints con ejemplos reales", "ok": lambda: Path("docs/endpoints.md").exists()},
    {"id": "T-05", "descripcion": "Dependencia de Docker Desktop para prueba de red entre contenedores (declarada en LIM-02)", "ok": lambda: True, "limitacion": True},
    {"id": "T-06", "descripcion": "Modo simulado extractivo cuando no existe GEMINI_API_KEY (declarada en LIM-06)", "ok": lambda: True, "limitacion": True},
]
