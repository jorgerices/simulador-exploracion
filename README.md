# Motor de Simulación Operativa — Exploración Geológica, Logueo DDH y QA/QC

Aplicación end-to-end para evaluación auténtica en Geología de Exploración con FastAPI, LangChain/RAG (ChromaDB), Agente con herramientas `@tool`, supervisión humana LangGraph, defensa anti-*prompt injection* en 3 capas, interfaz Streamlit contenerizada y observabilidad JSONL.

## Requisitos previos

- Python 3.11 o superior y entorno virtual (`.venv`).
- Docker Desktop (con Docker Compose v2) para ejecución contenerizada.
- Opcional: clave `GEMINI_API_KEY` de Google AI Studio (sin ella el servicio opera en `MODO_EJECUCION=simulado`).

## Instalación local y pruebas (`pytest`)

```bash
python -m venv .venv
source .venv/bin/activate   # En Windows Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt
python -m pytest -v
```

## Configuración de variables de entorno

1. Copia la plantilla sin secretos:
   ```bash
   cp .env.example .env
   ```
2. Edita `.env` (excluido en `.gitignore`) y define `MODO_EJECUCION=simulado` o `MODO_EJECUCION=gemini` con tu `GEMINI_API_KEY`.

## Arranque con Docker Compose

```bash
docker compose up --build
```

Servicios expuestos:
- **API FastAPI + Swagger**: `http://localhost:8000` (`http://localhost:8000/docs`)
- **Interfaz Streamlit**: `http://localhost:8501`

El vector store ChromaDB persiste en el volumen `chroma_data` y cada consulta queda registrada en `logs/consultas.jsonl` (fecha, pregunta, latencia por etapa, tokens de entrada/salida y costo estimado sin PII).

## Comprobación del despliegue

```bash
python verificar_ficha_completa.py
python verificar_servicio.py
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
python buscar_secretos.py
python verificar_entrega.py
python verificar_ejecucion.py
python verificar_registro.py
python verificar_matriz.py
python verificar_mitigaciones.py
python verificar_riesgos.py
python verificar_transferencia.py
python verificar_decisiones.py
python verificar_readme.py
```

## Documentación técnica y trazabilidad

- Ficha de diseño funcional y arquitectura: `docs/ficha_diseno_funcional.md` y `docs/diagrama_arquitectura.png`
- Decisiones de arquitectura (ADR-01 a ADR-06): `docs/decisiones.md`
- Inventario de limitaciones conocidas (LIM-01 a LIM-06): `docs/limitaciones.md`
- Matriz de riesgos auditable: `docs/matriz_riesgos.md`
- Documentación de endpoints con ejemplos reales: `docs/endpoints.md`
- Registro de pruebas HTTP y ejecución E2E: `docs/registro_pruebas.md` y `docs/registro_ejecucion.md`
- Declaración de respaldos y bitácora de ajustes: `docs/respaldos.md` y `docs/bitacora_ajustes.md`

## Detención y limpieza

```bash
docker compose down
# Para eliminar también el volumen del vector store:
docker compose down -v
```

## Solución de problemas

- **Puerto 8000 u 8501 ocupado**: detén procesos locales previos o ajusta los puertos en `compose.yml`.
- **Error de conexión entre Streamlit y la API**: confirma `docker compose ps` y `API_URL=http://api:8000`.
- **Sin clave API**: mantén `MODO_EJECUCION=simulado` en `.env` para operar offline sin costo.
