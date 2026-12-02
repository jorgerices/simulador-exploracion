# Core Bloque 32 (U2.7) — Observabilidad, Mitigación de Inyección, Versionado, Supervisión LangGraph y Matriz de Riesgos

Cuarta y última etapa previa al ensamble del **Gate 2** para el **Motor de Simulación Operativa en Geología de Exploración, Logueo DDH y Muestreo QA/QC**. Incorpora todas las capas de observabilidad, seguridad y gobernanza técnica de la Unidad 2.7 (Bloques 31 y 32).

*(El paso siguiente, en U2.8 / Gate 2, solo ensambla estas piezas ya terminadas en `servicio_rag.py`, `test_gate2.py` y `verificar_entorno.py`).*

## Qué agrega esta entrega (Actividad Core Bloque 32)

- `src/observabilidad.py`: logging estructurado JSON con `trace_id` aislado por `contextvars`, registro de consumo (`usage_metadata`), `HandlerDeTrazabilidad` y **cero PII ni texto crudo** (solo longitudes y huellas SHA-256).
- `src/seguridad.py`: defensa en 3 capas contra inyección de prompt indirecta sobre `Document.page_content`, delimitadores `<contexto_referencia>` y corte `RESPUESTA_SIN_CONTEXTO`.
- `src/registro_prompts.py`: `RegistroDePrompts` con 2 versiones reales (`v1 → v2`), huellas SHA-256 y comparación palabra por palabra con `diff_prompts`.
- `src/grafo_supervision.py`: puntos de supervisión humana reales con **LangGraph** (`interrupt()` + `Command(resume=True/False)`) tanto para aprobar despliegues de prompts como para autorizar acciones críticas irreversibles de QA/QC (Persona Competente), probando aprobación y rechazo.
- `src/matriz_riesgos.py` y `docs/matriz_riesgos.md`: matriz de 6 riesgos propios del simulador geológico con cálculo de puntaje, sensibilidad `[AL LIMITE]`, mitigación implementada por bloque y punto de supervisión para cada riesgo `ALTO` o `CRITICO`.
- `src/rag_simulador.py`: actualizado con filtro anti-inyección, separación `SystemMessage`/`HumanMessage` y trazabilidad `trace_id`.

## Instalación y ejecución

```bash
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 1. Versionado y diff de prompts (Paso 1 Bloque 32)
python -m src.registro_prompts

# 2. Punto de supervisión humana en LangGraph: aprobación y rechazo (Paso 2 Bloque 32)
python -m src.grafo_supervision

# 3. Matriz de riesgos y sensibilidad [AL LIMITE] (Paso 3 Bloque 32)
python -m src.matriz_riesgos

# 4. Pruebas unitarias (sin API)
python -m pytest tests/test_gobernanza_b32.py tests/test_personalizacion_b30.py -v
```
