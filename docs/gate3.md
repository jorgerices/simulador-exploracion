# Informe de Verificación — Gate 3 / Capstone

- **Fecha**: 2026-12-14 22:20 UTC
- **Modo**: `local sin Docker (provisional)`
- **Puntaje calculado**: **95.0 / 100.0**
- **Veredicto**: **PROVISIONAL (ejecutar con --con-docker en equipo con Docker Desktop)**

## Criterios de Rúbrica (100 puntos)

| ID | Criterio | Peso | Puntos | Evidencia |
| :---: | --- | :---: | :---: | --- |
| G3-1 | Problema, requerimientos y arquitectura | 10 | 10.0 | ficha: 5/5, decisiones: 7/7 |
| G3-2 | Funcionamiento de punta a punta | 25 | 25.0 | servicio: 16/16, demo: 5/5, ejecucion: 5/5 |
| G3-3 | Integración de IA, orquestación y RAG | 15 | 15.0 | servicio: 16/16, mitigaciones: 13/13 |
| G3-4 | Backend con FastAPI y Docker | 15 | 10.0 | dockerfile: 7/7, compose: 7/7, stack: pendiente (--con-docker) |
| G3-5 | QA y pruebas | 10 | 10.0 | matriz: 8/8, servicio: 16/16 |
| G3-6 | Seguridad, riesgos y trazabilidad | 10 | 10.0 | riesgos: 6/6, mitigaciones: 13/13, registro: 6/6 |
| G3-7 | Documentación técnica | 5 | 5.0 | readme: 8/8, transferencia: 6/6 |
| G3-8 | Demo y defensa | 10 | 10.0 | guion: 4/4, demo: 5/5 |

## Trazabilidad con Pauta de Proyecto Final (R1–R13)

| ID | Requerimiento | Evidencia en repositorio |
| :---: | --- | --- |
| R1 | Aplicación funcional de punta a punta | `README.md, api/main.py, interfaz/app_streamlit.py` |
| R2 | Uso de LangChain | `src/rag_simulador.py, src/agente_simulador.py, src/grafo_supervision.py` |
| R3 | Al menos 2 de 3: cadenas, RAG, agentes (3 de 3 implementadas) | `src/, docs/decisiones.md` |
| R4 | Llamada al LLM con prompts system/human separados | `src/prompts.py, src/registro_prompts.py` |
| R5 | Prevención de prompt injection en 3 capas | `src/seguridad.py, ataques.py, ensayo_demo.py` |
| R6 | Corpus >=3 docs, indexación sin duplicar y búsqueda de prueba | `data/corpus/ (6 docs), rag_indexer.py` |
| R7 | API FastAPI (/salud, /consultar, Pydantic, errores JSON, /docs) | `api/main.py, servicio/` |
| R8 | Pruebas pytest para R4, R5, R6 y R7 sin llamar al LLM | `tests/test_gate3_rubrica.py, tests/test_api.py` |
| R9 | Documentación completa + diagramas arquitectura y flujo + decisiones | `README.md, docs/diagrama_arquitectura.png, docs/diagrama_flujo_consulta.png, docs/decisiones.md` |
| R10 | Manejo de secretos (.env en .gitignore, .env.example limpio) | `.gitignore, .env.example, buscar_secretos.py` |
| R11 | Docker (Dockerfile, compose.yml, .env, volumen Chroma) | `Dockerfile, interfaz/Dockerfile, compose.yml` |
| R12 | Observabilidad JSONL por consulta | `logs/consultas.jsonl, servicio/logica.py` |
| R13 | Video demostrativo (máx. 5 min) enlazado en README | `README.md (sección Video demostrativo)` |
