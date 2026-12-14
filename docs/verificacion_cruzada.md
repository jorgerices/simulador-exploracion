# Verificación cruzada del despliegue contenerizado (Core Bloque 38)

Revisor: Jorge Alejandro Erices Ramírez (autorrevisión con protocolo de equipo limpio)
Fecha: 2026-12-14

## Resultado de los seis criterios

- VC-1 (instalación desde cero): PASA - `.env.example` y `compose.yml` permiten configurar sin modificar código.
- VC-2 (arranque reproducible): PASA - `docker compose up --build` levanta `api` (8000) e `interfaz` (8501) con `depends_on`.
- VC-3 (secretos fuera de la imagen): PASA - `buscar_secretos.py` reporta 0 hallazgos y `.env` está en `.gitignore` y `.dockerignore`.
- VC-4 (persistencia de vector store y logs): PASA - `chroma_data` persiste `/app/indice_gate2` y `./logs` persiste `consultas.jsonl`.
- VC-5 (comportamiento verificable): PASA - `verificar_dockerfile.py` (7/7 en ambos servicios) y `verificar_servicio.py` (16/16).
- VC-6 (documentación suficiente): PASA - `README.md` contiene las seis secciones de arranque, comprobación, limpieza y solución de problemas.

## Hallazgos y decisiones

- Hallazgo 1 (VC-3): Verificar explícitamente `.dockerignore` para impedir que `.env` o `.venv` entren al contexto de build.
  Decisión: aceptado. Cambio: se añadió `.dockerignore` excluyendo `.env`, `.venv`, `.git` e índices locales.

- Hallazgo 2 (VC-4): Asegurar que el volumen de logs sea montado en `./logs:/app/logs` para inspeccionar `logs/consultas.jsonl` desde el host.
  Decisión: aceptado. Cambio: se configuró el volumen `./logs:/app/logs` y la variable `RUTA_LOGS_JSONL` en `compose.yml`.
