# Registro de Decisiones de Arquitectura (Core Bloque 45 / R3 y R9)

## ADR-01: Combinación de RAG + Agente con herramientas + Supervisión LangGraph (R3)
- **Contexto**: La evaluación auténtica en Geología de Exploración exige responder consultas normativas con trazabilidad estricta (QA/QC) y al mismo tiempo ejecutar acciones con herramientas y control humano en decisiones irreversibles.
- **Decisión**: Integrar las tres técnicas solicitadas en el programa (cumpliendo con holgura el mínimo de 2 de 3 en R3): RAG sobre 6 protocolos en `data/corpus/`, Agente con herramientas `@tool` (`src/agente_simulador.py`) y grafo de supervisión humana LangGraph (`src/grafo_supervision.py`).
- **Alternativas descartadas**: Usar solo un prompt largo sin RAG (no escala ni garantiza citas) o un agente completamente autónomo sin supervisión (riesgo inaceptable en decisiones irreversibles de terreno).
- **Costo / trade-off**: Mayor cantidad de módulos y pruebas unitarias, compensado por trazabilidad completa y seguridad operativa.

## ADR-02: Modelo Gemini 2.5 Flash con respaldo determinista offline (`MODO_EJECUCION=simulado`)
- **Contexto**: Se necesita baja latencia, bajo costo por token y capacidad de ejecutar pruebas y demos sin depender de cuota externa.
- **Decisión**: Usar `gemini-2.5-flash` vía `GEMINI_API_KEY` para ejecución en vivo y un modo `simulado` determinista para `pytest`, CI y respaldo de demostración.
- **Alternativas descartadas**: Modelos de mayor tamaño/costo por consulta o dependencia exclusiva de red para pruebas unitarias.
- **Costo / trade-off**: En modo simulado la redacción es extractiva (basada en fragmentos del corpus) en lugar de síntesis generativa libre.

## ADR-03: Parámetros RAG (`chunk_size=700`, `chunk_overlap=100`, `k=3`) e indexación idempotente
- **Contexto**: Las mediciones del Bloque 28 mostraron que `k=3` alcanza `Recall@3=1.000` y `Precision@3=0.778` consumiendo 418 tokens, mientras `k=6` sube a 769 tokens sin mejorar cobertura.
- **Decisión**: Fijar `chunk_size=700`, `chunk_overlap=100`, `k=3` por defecto e indexación idempotente por hash/ID determinista en ChromaDB persistido en volumen Docker (`chroma_data`).
- **Alternativas descartadas**: `k=6` (duplica costo y ruido) o re-indexación acumulativa sin deduplicación (genera chunks duplicados).
- **Costo / trade-off**: Preguntas que cruzan más de 3 secciones extensas pueden requerir elevar `k` (configurable en `POST /consultar` entre 1 y 6).

## ADR-04: Prevención de prompt injection en 3 capas antes del LLM (R5)
- **Contexto**: Tanto la entrada del usuario como eventuales documentos contaminados pueden intentar alterar las reglas de QA/QC.
- **Decisión**: Separar estrictamente mensajes `system` y `human` (`src/registro_prompts.py`), delimitar el contexto recuperado con `<contexto_referencia>` y filtrar patrones sospechosos antes de invocar al LLM (`src/seguridad.py`).
- **Alternativas descartadas**: Confiar solo en instrucciones en el prompt de sistema (vulnerable a inyección indirecta).
- **Costo / trade-off**: Los filtros léxicos no cubren ofuscación leetspeak/homoglifos (documentado en `LIM-03`).

## ADR-05: API FastAPI con validación Pydantic v2 y errores JSON uniformes (R7)
- **Contexto**: La interfaz Streamlit y clientes externos necesitan contratos claros y predecibles.
- **Decisión**: Exponer `api/main.py` (delegando en `servicio/main.py`) con esquemas Pydantic v2, manejadores uniformes (`servicio/errores.py`) y documentación automática `/docs`.
- **Alternativas descartadas**: Flask sin validación declarativa ni esquema OpenAPI automático.
- **Costo / trade-off**: Exige mantener sincronizados esquemas y tabla de pruebas (`casos.py`).

## ADR-06: Contenerización con Docker Compose, volumen Chroma y observabilidad JSONL (R11 y R12)
- **Contexto**: La solución debe levantarse en cualquier equipo con un solo comando y auditar costos y latencias sin PII.
- **Decisión**: Definir `Dockerfile`, `interfaz/Dockerfile` y `compose.yml` con `env_file: .env`, volumen `chroma_data:/app/indice_gate2` y registro por consulta en `logs/consultas.jsonl`.
- **Alternativas descartadas**: Un único contenedor monolítico para API + UI o almacenar secretos en `Dockerfile`.
- **Costo / trade-off**: Requiere Docker Desktop instalado en la máquina evaluadora para la ejecución contenerizada completa.
