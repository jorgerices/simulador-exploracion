# Core Bloque 30 (U2.6) — Decisión Fundamentada de Estrategia de Personalización

Tercera etapa progresiva del **Motor de Simulación Operativa en Geología de Exploración, Logueo DDH y Muestreo QA/QC**. Construye sobre el agente (U2.4) y el flujo RAG persistido y medido (U2.5), incorporando estrictamente el entregable de la **Actividad Core del Bloque 30**: evaluación cuantitativa de RAG vs. Fine-tuning completo vs. PEFT, reporte explícito de empate, análisis de sensibilidad y documento de decisión fundamentada.

*(Aún no incluye las capas de observabilidad JSON, filtro anti-inyección, versionado de prompts ni supervisión LangGraph de la U2.7).*

## Qué agrega esta entrega (Actividad Core Bloque 30)

- `src/decision_personalizacion.py`: método puntuable de 5 preguntas aplicado al simulador de exploración geológica, detección explícita de empate (`RAG: 5`, `PEFT: 5`, `Fine-tuning completo: 1`) y análisis de sensibilidad invirtiendo cada criterio.
- `docs/decision_personalizacion.md`: documento formal con las 4 secciones exigidas (problema, resultado del método, técnica elegida resolviendo el empate con criterio técnico/costo, y estimación cuantitativa de recursos).
- `tests/test_personalizacion_b30.py`: pruebas unitarias del método de decisión, sensibilidad y estructura del documento (más las pruebas heredadas de U2.5).

## Instalación y ejecución

```bash
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 1. Ejecutar el método de decisión y regenerar docs/decision_personalizacion.md
python -m src.decision_personalizacion

# 2. Correr pruebas unitarias (sin API)
python -m pytest tests/test_personalizacion_b30.py tests/test_rag_b28.py -v
```
