# Motor de Simulación Operativa — Exploración Geológica, Logueo DDH y QA/QC

Aplicación end-to-end con FastAPI, LangChain/RAG (ChromaDB), Agente con herramientas y supervisión LangGraph, prevención de *prompt injection* en 3 capas, interfaz Streamlit y observabilidad JSONL.

## Requisitos previos

- Python 3.11 o superior y entorno virtual (`.venv`).
- Docker Desktop (con Docker Compose v2) para ejecución contenerizada.
- Opcional: clave `GEMINI_API_KEY` de Google AI Studio (sin ella el sistema opera en `MODO_EJECUCION=simulado`).

## Configuración de variables de entorno

1. Copia la plantilla sin secretos:
   ```bash
   cp .env.example .env
   ```
2. Edita `.env` (nunca se sube a Git) y define `MODO_EJECUCION=simulado` o `MODO_EJECUCION=gemini` con tu `GEMINI_API_KEY`.

## Arranque con Docker Compose

```bash
docker compose up --build
```

Servicios expuestos:
- **API FastAPI + Swagger**: `http://localhost:8000` (`http://localhost:8000/docs`)
- **Interfaz Streamlit**: `http://localhost:8501`

El índice vectorial ChromaDB vive en el volumen persistente `chroma_data` y los logs de observabilidad en `./logs/consultas.jsonl`.

## Comprobación del despliegue

```bash
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
python buscar_secretos.py
python verificar_entrega.py
python verificar_stack.py
```

## Detención y limpieza

```bash
docker compose down
# Para eliminar también el volumen del vector store:
docker compose down -v
```

## Solución de problemas

- **Puerto 8000 u 8501 ocupado**: detén otros procesos locales o ajusta el mapeo de puertos en `compose.yml`.
- **Error de conexión desde Streamlit a la API**: verifica que ambos servicios estén activos con `docker compose ps` y que `API_URL=http://api:8000` esté definido en `compose.yml`.
- **Sin clave API**: mantén `MODO_EJECUCION=simulado` en `.env` para operar sin llamadas externas.
