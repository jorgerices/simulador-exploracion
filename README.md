# Motor de Simulación Operativa — Geología de Exploración, Logueo y QA/QC (Gate 2)

Servicio IA modular con RAG persistido, motor de simulación operativa bajo presión (decisiones, consecuencias encadenadas y andamiaje progresivo de 3 niveles), observabilidad estructurada sin PII, mitigación de inyección de prompt, versionado de prompts y supervisión humana real en LangGraph.

Diseñado para **educación superior técnico-profesional** y **capacitación operativa en minería y exploración geológica**, cumpliendo las **6 dimensiones** y los **4 criterios no compensables** del **Gate 2** de la Especialización en Desarrollo con IA Generativa.

## Estructura del repositorio

```text
├── servicio_rag.py                    # Punto de entrada principal (demo Gate 2 + modo interactivo)
├── verificar_entorno.py               # Verificación previa a la corrida final
├── test_gate2.py                      # Suite de los 4 criterios NO COMPENSABLES (+ inyección y rechazo)
├── data/corpus/                       # 6 protocolos técnicos de exploración geológica, logueo y QA/QC
├── src/
│   ├── rag_simulador.py               # Indexación Chroma persistida, IDs explícitos, actualización incremental y RAG citado
│   ├── motor_simulacion.py            # Estado por sesión, reloj/presión, consecuencias encadenadas y andamiaje 3 niveles
│   ├── observabilidad.py              # Logs JSON, trace_id (contextvars), hashes SHA-256 (cero PII) y callback LangChain
│   ├── seguridad.py                   # Defensa en 3 capas contra inyección sobre Document.page_content
│   ├── registro_prompts.py            # Versionado de prompts con huella SHA-256 y diff_prompts
│   ├── grafo_supervision.py           # Grafos LangGraph (interrupt/Command) para prompts y acciones QA/QC críticas
│   ├── evaluador_rag.py               # Precision@k, Recall@k y F1 sobre 12 preguntas etiquetadas del corpus
│   ├── registro_latencia.py           # Tiempos por etapa (perf_counter), tokens y costo en JSONL
│   ├── decision_personalizacion.py    # Método de 5 preguntas (RAG vs FT vs PEFT) + sensibilidad
│   ├── matriz_riesgos.py              # 6 riesgos propios del dominio + [AL LIMITE] + supervisión
│   └── preflight.py                   # Chequeo sin API de corpus, índice y .gitignore
├── docs/
│   ├── decision_personalizacion.md    # Decisión fundamentada (Bloque 30)
│   ├── matriz_riesgos.md              # Matriz de riesgos y puntos de supervisión (Bloque 32)
│   └── registro_ensayo_gate2.md       # Registro del ensayo funcional y autoevaluación Gate 2
└── tests/
    └── test_simulador.py              # Pruebas unitarias del motor, andamiaje, seguridad, métricas y riesgos
```

## Instalación limpia (reproducible)

```bash
# 1. Crear y activar entorno virtual (Python 3.10+)
python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# macOS / Linux / WSL:
source .venv/bin/activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Configurar variables de entorno (nunca commitear .env)
cp .env.example .env
# (En Windows PowerShell: Copy-Item .env.example .env)
# Edita .env y coloca tu GEMINI_API_KEY si ejecutarás en modo real ("gemini").
```

## Ejecución paso a paso

### 1. Verificar entorno
```bash
python verificar_entorno.py
```

### 2. Ejecutar corrida integral del Gate 2 (indexar/reutilizar, recuperar, citar, auditar y supervisión LangGraph)
```bash
# Modo simulado (corre sin cuota ni API key; ideal para pruebas locales)
python servicio_rag.py --modo simulado

# Modo real con Google Gemini API (usa GEMINI_API_KEY de tu .env)
python servicio_rag.py --modo gemini
```

### 3. Probar el simulador operativo interactivo (4 turnos bajo presión + andamiaje)
```bash
python servicio_rag.py --interactivo --modo simulado
# O con Gemini real:
python servicio_rag.py --interactivo --modo gemini
```

### 4. Correr la evaluación RAG, latencia/costo, preflight y generadores de documentación
```bash
python -m src.evaluador_rag
python -m src.registro_latencia
python -m src.decision_personalizacion
python -m src.matriz_riesgos
python -m src.preflight
```

### 5. Ejecutar todas las pruebas automáticas (incluidos los 4 criterios no compensables)
```bash
python -m pytest test_gate2.py tests/test_simulador.py -v
```

## Verificación de seguridad antes de subir a GitHub

```bash
git check-ignore .env indice_gate2/
```
Debe imprimir `.env` e `indice_gate2/`, confirmando que ni tus credenciales ni el índice vectorial persistido se suben al repositorio.
