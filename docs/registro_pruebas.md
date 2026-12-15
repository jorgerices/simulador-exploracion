# Registro de Pruebas de API (Core Bloque 36)

- **Fecha**: 2026-12-15 01:37 UTC
- **Servicio probado**: Motor de Simulación Operativa (`api/main.py` / `servicio/main.py`)
- **Modo de ejecución**: HTTP externo (http://127.0.0.1:8000)
- **Resultado global**: 16 de 16 casos aprobados

| ID | Descripción | Método | Ruta | Esperado | Obtenido | Resultado |
| --- | --- | --- | --- | :---: | :---: | :---: |
| V-01 | CA-01: verificación de salud del servicio | `GET` | `/salud` | 200 | 200 | PASA |
| V-02 | CA-02: consulta normativa QA/QC con citas de fuente | `POST` | `/consultar` | 200 | 200 | PASA |
| V-03 | CA-03: consulta fuera de cobertura del corpus (resultado vacío controlado) | `POST` | `/consultar` | 200 | 200 | PASA |
| V-04 | Consulta de paso operativo válido PASO-01 | `GET` | `/escenarios/PASO-01` | 200 | 200 | PASA |
| V-05 | CA-04: decisión crítica en simulador activa supervisión humana | `POST` | `/simulador/decidir` | 200 | 200 | PASA |
| V-06 | CA-05: bloqueo de prompt injection antes del LLM | `POST` | `/consultar` | 200 | 200 | PASA |
| I-01 | POST /consultar sin campo obligatorio pregunta | `POST` | `/consultar` | 422 | 422 | PASA |
| I-02 | POST /consultar con pregunta demasiado corta (2 caracteres) | `POST` | `/consultar` | 422 | 422 | PASA |
| I-03 | POST /consultar con pregunta solo de espacios | `POST` | `/consultar` | 422 | 422 | PASA |
| I-04 | POST /consultar con pregunta que excede 500 caracteres | `POST` | `/consultar` | 422 | 422 | PASA |
| I-05 | POST /consultar con tipo de dato inválido (número en vez de texto) | `POST` | `/consultar` | 422 | 422 | PASA |
| I-06 | POST /consultar con cuerpo JSON malformado | `POST` | `/consultar` | 422 | 422 | PASA |
| I-07 | GET /escenarios/ABC con identificador mal formado | `GET` | `/escenarios/ABC` | 422 | 422 | PASA |
| I-08 | GET /escenarios/PASO-99 recurso inexistente (404 uniforme) | `GET` | `/escenarios/PASO-99` | 404 | 404 | PASA |
| I-09 | GET /consultar método HTTP no permitido (405 uniforme) | `GET` | `/consultar` | 405 | 405 | PASA |
| I-10 | GET /ruta-inexistente ruta no registrada (404 uniforme) | `GET` | `/ruta-inexistente` | 404 | 404 | PASA |
