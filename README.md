# Core Bloque 28 (U2.5) — Flujo RAG Persistido, Evaluación, Latencia y Costo

Segunda etapa progresiva del **Motor de Simulación Operativa en Geología de Exploración, Logueo DDH y Muestreo QA/QC**. Reemplaza el diccionario básico de la U2.4 por un flujo **RAG real con Chroma persistido**, citación de fuentes, evaluación `Precision@k / Recall@k / F1` e instrumentación de latencia por etapa y tokens.

*(Aún no incluye la decisión de personalización de U2.6 ni las capas de observabilidad JSON/inyección/LangGraph de U2.7).*

## Qué incluye esta entrega (Actividad Core Bloque 28)

- `data/corpus/01..06*.md`: 6 protocolos técnicos de logueo DDH, corte half-core, QA/QC, cadena de custodia, anomalías en sondaje y seguridad/ética.
- `src/rag_simulador.py`: indexación persistente en Chroma con IDs explícitos, verificación de integridad, actualización incremental y recuperación citada (`[fuente: ...]`).
- `src/evaluador_rag.py`: evaluación sobre 12 preguntas etiquetadas antes de correr el retriever (`docs/resultados_evaluacion_rag.txt`).
- `src/registro_latencia.py`: medición por etapa (`embed_y_busqueda`, `armado_prompt`, `generacion`), tokens reales y comparación `k=3` vs `k=6` guardada en `registros_latencia_costo.jsonl`.
- `src/preflight.py`: chequeo automático sin API del corpus, índice persistido y `.gitignore`.
- Base heredada de U2.4: `src/motor_simulacion.py`, `src/agente_simulador.py`, `docs/limites_autonomia_agente.md`.

## Instalación y ejecución

```bash
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env        # Completa GEMINI_API_KEY y MODO_EJECUCION=gemini si correrás en vivo

# 1. Indexar y registrar latencia/costo (3 preguntas + comparación k=3 vs k=6)
python -m src.registro_latencia

# 2. Evaluar precisión y exhaustividad del RAG sobre los 12 casos
python -m src.evaluador_rag

# 3. Chequeo preflight y pruebas unitarias
python -m src.preflight
python -m pytest tests/test_rag_b28.py -v
```
