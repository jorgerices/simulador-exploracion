# Core Bloque 23 (U2.4) — Agente con Herramientas, Memoria y Límites de Autonomía

Primera etapa progresiva del **Motor de Simulación Operativa en Geología de Exploración, Logueo DDH y Muestreo QA/QC** (previa a la incorporación de RAG en U2.5, personalización en U2.6 y gobernanza/LangGraph en U2.7).

## Qué incluye esta entrega (Actividad Core Bloque 23)

- `src/agente_simulador.py`: agente LangChain (`create_tool_calling_agent` + `AgentExecutor` con `return_intermediate_steps=True`), memoria por `session_id` (`RunnableWithMessageHistory`), registro de trazas (`trazas_agente.jsonl`) y 3 herramientas clasificadas por riesgo:
  - `consultar_protocolo_basico` (riesgo bajo — diccionario simple en memoria que en el Bloque 28 será reemplazado por Chroma RAG).
  - `calcular_tcr_rqd` (riesgo bajo — cálculo geotécnico validado con `args_schema` Pydantic).
  - `congelar_lote_qaqc` (riesgo alto — acción irreversible protegida con `esperar_aprobacion()` y `registrar_aprobacion()`).
- `src/motor_simulacion.py`: lógica inicial de turnos, consecuencias y estado por sesión conectada al diccionario básico.
- `docs/limites_autonomia_agente.md`: clasificación de riesgo, aprobación humana, plan de revisión de trazas y protocolo ante comportamiento inesperado.
- `trazas_agente.jsonl`: trazas verificables con herramientas de riesgo bajo y alto.
- `tests/test_agente_b23.py`: pruebas unitarias sin consumo de API.

## Instalación y verificación rápida

```bash
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env        # Completa tu GEMINI_API_KEY si ejecutarás el agente en vivo

# Pruebas unitarias (sin API)
python -m pytest tests/test_agente_b23.py -v

# Verificación de aprobación humana y trazas exigida por el Bloque 23
grep -n "esperar_aprobacion(" src/agente_simulador.py
wc -l trazas_agente.jsonl
grep -c '"herramienta": "congelar_lote_qaqc"' trazas_agente.jsonl
```
