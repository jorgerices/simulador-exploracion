# Registro del Ensayo Funcional y Autoevaluación — Gate 2

## 1. Registro del Ensayo de Integración (Bloque S1)

- **Fecha:** 2026-11-23
- **Dominio del servicio:** Motor de Simulación Operativa para Geología de Exploración, Logueo DDH y Muestreo QA/QC.
- **Hallazgos preventivos resueltos durante la integración:**
  1. **Interfaz de `Document` en el filtro anti-inyección:** Se aseguró que `filtrar_documentos_sospechosos` lea `d.page_content` (interfaz real de LangChain) y no un atributo ficticio `d.contenido`, evitando el `AttributeError` del Bloque 31.
  2. **Propagación de logs para auditoría automática (`pytest caplog`):** Se corrigió el patrón `logger.propagate = True` (y se evitó el typo `propage`) asegurando a la vez que ningún evento registre texto crudo ni PII, solo longitudes y hashes SHA-256.
  3. **Reutilización de índice persistido:** `cargar_o_crear_indice()` verifica `vectorstore.get()["ids"]` antes de indexar para emitir `indice_reutilizado` y evitar duplicación de chunks entre corridas.
  4. **Corte seguro ante contexto comprometido:** Cuando todos los documentos recuperados contienen inyección, `responder_consulta()` corta antes de invocar al modelo y devuelve `RESPUESTA_SIN_CONTEXTO` registrando el evento `sin_contexto_confiable`.

## 2. Verificación de los 4 Criterios No Compensables

| Criterio No Compensable | Prueba automática (`test_gate2.py`) | Estado |
| :--- | :--- | :---: |
| 1. Pipeline corre de punta a punta sin excepciones | `test_1_pipeline_sin_excepciones` | Verificado |
| 2. Cada respuesta cita explícitamente su fuente | `test_2_respuesta_cita_fuente` | Verificado |
| 3. Logs estructurados sin PII ni contenido crudo | `test_3_logs_sin_contenido_crudo` | Verificado |
| 4. Punto de supervisión humana real (`interrupt`/`Command`) | `test_4_supervision_pausa_y_reanuda` + `test_6` | Verificado |

## 3. Autoevaluación Ponderada de la Rúbrica Gate 2

| Dimensión | Peso | Evidencia en el repositorio |
| :--- | :---: | :--- |
| Pipeline RAG funcional | 25 % | `src/rag_simulador.py`, `data/corpus/01..06*.md`, `servicio_rag.py` |
| Calidad de recuperación y citación | 15 % | `src/evaluador_rag.py` (12 casos etiquetados), cita `[fuente: ...]` |
| Costo, latencia y checklist operativo | 10 % | `src/registro_latencia.py`, `src/preflight.py`, `verificar_entorno.py` |
| Personalización justificada | 15 % | `src/decision_personalizacion.py`, `docs/decision_personalizacion.md` |
| Observabilidad y trazabilidad | 15 % | `src/observabilidad.py` (JSON + `trace_id` + SHA-256 + `BaseCallbackHandler`) |
| Seguridad, versionado y gobernanza | 20 % | `src/seguridad.py`, `src/registro_prompts.py`, `src/grafo_supervision.py`, `src/matriz_riesgos.py`, `docs/matriz_riesgos.md` |
