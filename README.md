# Motor de Simulación Operativa — Exploración Geológica, Logueo DDH y QA/QC (Gate 3 / Capstone)

Aplicación end-to-end para entrenamiento y evaluación auténtica en Geología de Exploración. Combina **FastAPI**, **LangChain + RAG (ChromaDB)**, **Agente con herramientas `@tool`**, **supervisión humana LangGraph**, **prevención de prompt injection en 3 capas**, **interfaz Streamlit contenerizada** y **observabilidad JSONL sin PII**.

![Diagrama de arquitectura](docs/diagrama_arquitectura.png)

## Requisitos previos

- Python 3.11 o superior y entorno virtual (`.venv`).
- Docker Desktop (con Docker Compose v2) para levantar la solución contenerizada.
- Opcional: clave `GEMINI_API_KEY` de Google AI Studio (si no se define, la aplicación opera en `MODO_EJECUCION=simulado` sin llamadas externas).

## Instalación local y ejecución de pruebas (`pytest`)

```bash
python -m venv .venv
source .venv/bin/activate   # En Windows Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt
python -m pytest -v
```

Para indexar el corpus propio sin duplicados y probar la recuperación de chunks (R6):
```bash
python rag_indexer.py --indexar --buscar "tasa minima blancos duplicados estandares QA/QC"
```

## Configuración de variables de entorno

1. Copia la plantilla sin valores secretos:
   ```bash
   cp .env.example .env
   ```
2. Completa `.env` (archivo excluido en `.gitignore` y `.dockerignore`):
   - `MODO_EJECUCION=simulado` (offline determinista) o `MODO_EJECUCION=gemini` (con tu `GEMINI_API_KEY`).

## Arranque con Docker Compose

```bash
docker compose up --build
```

Servicios disponibles:
- **API FastAPI + documentación Swagger (`/docs`)**: `http://localhost:8000/docs`
- **Interfaz web Streamlit**: `http://localhost:8501`

La llave API entra únicamente vía `.env` (nunca dentro de la imagen Docker), el vector store ChromaDB persiste en el volumen `chroma_data` y cada consulta se registra en `logs/consultas.jsonl`.

Para ejecutar la interfaz Streamlit en modo local sin Docker (con la API levantada con `uvicorn api.main:app --reload`):
```bash
streamlit run app_streamlit.py
```

## Flujo de una consulta

![Flujo de consulta end-to-end](docs/diagrama_flujo_consulta.png)

## Comprobación del despliegue y verificador Gate 3

```bash
python -m pytest -v
python ensayo_demo.py
python verificar_gate3.py --escribir
# Con Docker Desktop en marcha y `docker compose up -d`:
python verificar_gate3.py --con-docker --escribir
```

## Cumplimiento de Pauta Proyecto Final (R1–R13)

| ID | Requerimiento | Evidencia verificable |
| :---: | --- | --- |
| R1 | Aplicación funcional de punta a punta | `api/main.py`, `interfaz/app_streamlit.py`, `ensayo_demo.py` |
| R2 | Uso de LangChain | `src/rag_simulador.py`, `src/agente_simulador.py`, `src/grafo_supervision.py` |
| R3 | Al menos 2 de 3 (cadenas, RAG, agentes) | 3 de 3 implementadas y justificadas en `docs/decisiones.md` |
| R4 | Prompts `system` y `human` separados | `src/prompts.py`, `src/registro_prompts.py` |
| R5 | Prevención de prompt injection en 3 capas | `src/seguridad.py`, `ataques.py`, `ensayo_demo.py` |
| R6 | Corpus >=3 docs, indexación sin duplicar y búsqueda | `data/corpus/` (6 docs), `rag_indexer.py` |
| R7 | API FastAPI (`/salud`, `/consultar`, Pydantic, errores JSON, `/docs`) | `api/main.py`, `servicio/`, `docs/endpoints.md` |
| R8 | Pruebas `pytest` para R4, R5, R6 y R7 sin LLM | `tests/test_gate3_rubrica.py`, `tests/test_api.py` |
| R9 | Documentación, diagramas y justificación de decisiones | `README.md`, `docs/diagrama_arquitectura.png`, `docs/diagrama_flujo_consulta.png`, `docs/decisiones.md` |
| R10 | Manejo de secretos (`.env` en `.gitignore`, `.env.example`) | `.gitignore`, `.env.example`, `buscar_secretos.py` |
| R11 | Docker (`Dockerfile`, `compose.yml`, `.env`, volumen Chroma) | `Dockerfile`, `interfaz/Dockerfile`, `compose.yml` |
| R12 | Observabilidad en `logs/*.jsonl` | `logs/consultas.jsonl` (fecha, pregunta, latencia por etapa, tokens, costo) |
| R13 | Video demostrativo (máx. 5 minutos) | Ver sección siguiente |

## Video demostrativo (R13 — máximo 5 minutos)

- **Enlace al video**: [Ver demostración en video (Google Drive)](https://drive.google.com/file/d/17AyjUVrByosrJQRrN56ACyVhHm2tDn21/view?usp=drive_link)
- **Guion cubierto en el video** (`docs/defensa.md`):
  1. Arranque limpio con `docker compose up` (`http://localhost:8000/docs` y `http://localhost:8501`).
  2. Consulta técnica de punta a punta con citas a `data/corpus/`.
  3. Ataque de *prompt injection* bloqueado en vivo (`bloqueado: true`).
  4. Inspección de la línea recién agregada en `logs/consultas.jsonl`.

## Documentación técnica del proyecto

- Informe de verificación Gate 3: `docs/gate3.md`
- Guion de defensa técnica: `docs/defensa.md`
- Ficha de diseño funcional: `docs/ficha_diseno_funcional.md`
- Decisiones de arquitectura (ADR-01 a ADR-06): `docs/decisiones.md`
- Limitaciones conocidas (LIM-01 a LIM-06): `docs/limitaciones.md`
- Matriz de riesgos auditable: `docs/matriz_riesgos.md`
- Documentación de endpoints: `docs/endpoints.md`
- Registro de pruebas HTTP y ejecución E2E: `docs/registro_pruebas.md`, `docs/registro_ejecucion.md`
- Respaldos y bitácora de ajustes: `docs/respaldos.md`, `docs/bitacora_ajustes.md`

## Detención y limpieza

```bash
docker compose down
# Para borrar también el volumen del vector store:
docker compose down -v
```

## Solución de problemas

- **Puerto 8000 u 8501 ocupado**: detén procesos previos o cambia el mapeo en `compose.yml`.
- **Error de conexión entre Streamlit y la API**: confirma `docker compose ps` y `API_URL=http://api:8000`.
- **Sin clave Gemini**: deja `MODO_EJECUCION=simulado` en `.env` para ejecutar toda la demo offline.
