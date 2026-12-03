# Motor de Simulación Operativa - Exploración geológica, logueo y QA/QC

Servicio IA modular con RAG persistido, motor de simulación operativa bajo presión (decisiones, consecuencias encadenadas y andamiaje progresivo de 3 niveles), observabilidad estructurada sin PII, mitigación de inyección de prompt, versionado de prompts, supervisión humana real en LangGraph e interfaz gráfica en Streamlit.

Diseñado para **educación superior técnico-profesional** y **capacitación operativa en minería y exploración geológica**, cumpliendo las **6 dimensiones** y los **4 criterios no compensables** del **Gate 2** de la Especialización en Desarrollo con IA Generativa.

## Estructura del repositorio

```text
├── servicio_rag.py                    # Punto de entrada principal (demostración Gate 2 + modo interactivo en consola)
├── app_streamlit.py                   # Interfaz gráfica web en Streamlit conectada a los módulos de src/
├── verificar_entorno.py               # Verificación previa a la corrida final
├── test_gate2.py                      # Suite de los 4 criterios NO COMPENSABLES (+ inyección y rechazo)
├── data/corpus/                       # 6 protocolos técnicos de exploración geológica, logueo y QA/QC
├── src/
│   ├── rag_simulador.py               # Indexación Chroma persistida, IDs explícitos, actualización incremental y RAG citado
│   ├── motor_simulacion.py            # Estado por sesión, reloj/presión, consecuencias encadenadas y andamiaje 3 niveles
│   ├── agente_simulador.py            # Agente LangChain con herramientas, memoria por sesión y aprobación humana (Core 23)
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
│   ├── limites_autonomia_agente.md    # Clasificación de riesgo y límites de autonomía del agente (Bloque 23)
│   ├── decision_personalizacion.md    # Decisión fundamentada (Bloque 30)
│   ├── matriz_riesgos.md              # Matriz de riesgos y puntos de supervisión (Bloque 32)
│   └── registro_ensayo_gate2.md       # Registro del ensayo funcional y autoevaluación Gate 2
└── tests/
    ├── test_simulador.py              # Pruebas unitarias del motor, andamiaje, seguridad, métricas y riesgos
    ├── test_personalizacion_b30.py    # Pruebas unitarias del método de decisión y sensibilidad
    └── test_gobernanza_b32.py         # Pruebas unitarias de prompts, riesgos, inyección y observabilidad
```

## Instalación limpia (reproducible)

```bash
# 1. Crear y activar entorno virtual (Python 3.10+)
python -m venv venv
# Windows (Git Bash / UCRT64):
source venv/Scripts/activate
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# macOS / Linux / WSL:
source venv/bin/activate

# 2. Instalar dependencias del núcleo
pip install -r requirements.txt

# 3. Configurar variables de entorno (nunca commitear .env)
cp .env.example .env
# (En Windows PowerShell: Copy-Item .env.example .env)
# Edita .env y coloca tu GEMINI_API_KEY si ejecutarás en modo real ("gemini").
```

## Interfaz gráfica en Streamlit (`app_streamlit.py`)

La interfaz gráfica permite operar el simulador completo desde el navegador sin usar la terminal para elegir turnos ni aprobar acciones críticas.

### Cómo instalar y ejecutar Streamlit

```bash
# 1. Con tu entorno virtual activo, instala Streamlit (solo la primera vez)
pip install streamlit

# 2. Inicia la aplicación web
streamlit run app_streamlit.py
```

El comando abrirá automáticamente la interfaz en tu navegador (por defecto en `http://localhost:8501`). Para detener el servidor cuando termines, presiona **`Ctrl + C`** en la terminal.

### Cómo usar la interfaz paso a paso

1. **Barra lateral — Configuración y consulta libre**:
   * **Modo de ejecución RAG**: elige entre `simulado` (corre sin API key ni cuota) y `gemini` (usa tu `GEMINI_API_KEY` configurada en `.env`). Cada modo utiliza su propio índice persistido (`indice_gate2/` para Gemini e `indice_gate2_simulado/` para simulado), por lo que puedes cambiar de modo sin conflictos de dimensiones en Chroma.
   * **Reiniciar simulación**: genera un nuevo `session_id` y reinicia el tablero desde el Turno 1.
   * **Consulta libre a protocolos (RAG)**: escribe cualquier pregunta técnica sobre logueo, muestreo o QA/QC y pulsa **Consultar protocolos** para obtener una respuesta citada con fuentes, `trace_id` y latencia total en milisegundos.
2. **Tablero operativo superior**:
   * Muestra en tiempo real cuatro indicadores de la campaña: **Tiempo restante (min)**, **Integridad QA/QC (%)**, **Riesgo operativo (%)** y **Puntaje acumulado (/100)**, junto a una barra de progreso de los 4 turnos.
3. **Resolución de turnos y andamiaje progresivo de 3 niveles**:
   * En cada turno verás la ubicación, la alerta de **Presión operativa** y la situación técnica del sondaje DDH-14.
   * Antes de decidir, puedes pedir apoyo con tres niveles crecientes (cada consulta descuenta **2 minutos** del reloj):
     * **Nivel 1: Pista orientadora** (indicio conceptual sin revelar la respuesta).
     * **Nivel 2: Norma RAG citada** (extracto normativo recuperado desde `data/corpus/` con citas y `trace_id`).
     * **Nivel 3: Guía estructurada** (criterio paso a paso para resolver el turno).
   * Selecciona una opción (`A`, `B` o `C`) y pulsa **Confirmar decisión**.
4. **Panel de Supervisión Humana (LangGraph)**:
   * Cuando una decisión dispara una acción crítica irreversible (por ejemplo, congelar formalmente un lote de laboratorio por falla de CRM), el flujo se pausa automáticamente mediante `interrupt()` y despliega un panel de advertencia para la Persona Competente con dos botones:
     * **Aprobar acción crítica (`Command resume=True`)**: autoriza y ejecuta la acción.
     * **Rechazar y mantener en revisión (`Command resume=False`)**: detiene la ejecución y deja el lote en revisión.
5. **Retroalimentación normativa e informe final**:
   * Después de cada turno aparece un banner con la consecuencia operativa y un desplegable **Ver retroalimentación normativa citada (RAG)** con las fuentes exactas y el `trace_id`.
   * Al completar el Turno 4, se muestra el **Informe de desempeño operativo** (aprobado con puntaje `>= 75` e integridad QA/QC `>= 80 %`), el historial de consecuencias acumuladas y el botón **Iniciar nueva campaña simulada**.

## Ejecución por consola

### 1. Verificar entorno
```bash
python verificar_entorno.py
```

### 2. Ejecutar corrida integral de lo que se evalùa en el Gate 2 (indexar/reutilizar, recuperar, citar, auditar y supervisión LangGraph)
```bash
# Modo simulado (corre sin cuota ni API key; ideal para pruebas locales)
python servicio_rag.py --modo simulado

# Modo real con Google Gemini API (usa GEMINI_API_KEY de tu .env)
python servicio_rag.py --modo gemini
```

*(Si ejecutas `servicio_rag.py` cambiando entre `--modo simulado` y `--modo gemini`, borra antes `indice_gate2/` con `rm -rf indice_gate2` para evitar choque de dimensiones entre embeddings de 768 y 3072).*

### 3. Probar el simulador operativo interactivo por consola (4 turnos + andamiaje)
```bash
python servicio_rag.py --interactivo --modo simulado
# O con Gemini real:
python servicio_rag.py --interactivo --modo gemini
```
Termina automáticamente al completar el Turno 4, o en cualquier momento con **`Ctrl + C`**.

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
git check-ignore .env indice_gate2/ indice_gate2_simulado/ indice_gate2_test/
```
Debe listar esas rutas, confirmando que ni tus credenciales ni los índices vectoriales persistidos se suben al repositorio.
