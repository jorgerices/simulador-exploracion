"""Rúbrica oficial del Gate 3 expresada como datos (8 criterios = 100 pts + mapa R1–R13)."""

from __future__ import annotations

CRITERIOS_GATE3: list[dict] = [
    {"id": "G3-1", "nombre": "Problema, requerimientos y arquitectura", "peso": 10, "fuentes": ["ficha", "decisiones"]},
    {"id": "G3-2", "nombre": "Funcionamiento de punta a punta", "peso": 25, "fuentes": ["servicio", "demo", "ejecucion"]},
    {"id": "G3-3", "nombre": "Integración de IA, orquestación y RAG", "peso": 15, "fuentes": ["servicio", "mitigaciones"]},
    {"id": "G3-4", "nombre": "Backend con FastAPI y Docker", "peso": 15, "fuentes": ["dockerfile", "compose", "stack"]},
    {"id": "G3-5", "nombre": "QA y pruebas", "peso": 10, "fuentes": ["matriz", "servicio"]},
    {"id": "G3-6", "nombre": "Seguridad, riesgos y trazabilidad", "peso": 10, "fuentes": ["riesgos", "mitigaciones", "registro"]},
    {"id": "G3-7", "nombre": "Documentación técnica", "peso": 5, "fuentes": ["readme", "transferencia"]},
    {"id": "G3-8", "nombre": "Demo y defensa", "peso": 10, "fuentes": ["guion", "demo"], "evaluador": "Confirmación en vivo de exposición oral y video R13"},
]

REQUERIMIENTOS_PAUTA_R1_R13: list[tuple[str, str, str]] = [
    ("R1", "Aplicación funcional de punta a punta", "README.md, api/main.py, interfaz/app_streamlit.py"),
    ("R2", "Uso de LangChain", "src/rag_simulador.py, src/agente_simulador.py, src/grafo_supervision.py"),
    ("R3", "Al menos 2 de 3: cadenas, RAG, agentes (3 de 3 implementadas)", "src/, docs/decisiones.md"),
    ("R4", "Llamada al LLM con prompts system/human separados", "src/prompts.py, src/registro_prompts.py"),
    ("R5", "Prevención de prompt injection en 3 capas", "src/seguridad.py, ataques.py, ensayo_demo.py"),
    ("R6", "Corpus >=3 docs, indexación sin duplicar y búsqueda de prueba", "data/corpus/ (6 docs), rag_indexer.py"),
    ("R7", "API FastAPI (/salud, /consultar, Pydantic, errores JSON, /docs)", "api/main.py, servicio/"),
    ("R8", "Pruebas pytest para R4, R5, R6 y R7 sin llamar al LLM", "tests/test_gate3_rubrica.py, tests/test_api.py"),
    ("R9", "Documentación completa + diagramas arquitectura y flujo + decisiones", "README.md, docs/diagrama_arquitectura.png, docs/diagrama_flujo_consulta.png, docs/decisiones.md"),
    ("R10", "Manejo de secretos (.env en .gitignore, .env.example limpio)", ".gitignore, .env.example, buscar_secretos.py"),
    ("R11", "Docker (Dockerfile, compose.yml, .env, volumen Chroma)", "Dockerfile, interfaz/Dockerfile, compose.yml"),
    ("R12", "Observabilidad JSONL por consulta", "logs/consultas.jsonl, servicio/logica.py"),
    ("R13", "Video demostrativo (máx. 5 min) enlazado en README", "README.md (sección Video demostrativo)"),
]
