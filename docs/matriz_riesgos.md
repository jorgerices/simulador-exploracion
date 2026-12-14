# Matriz de Riesgos con Mitigaciones Verificadas (Core Bloque 43)

| ID | Riesgo | Inicial (P×I) | Mitigación implementada | Residual (P×I) | Evidencia ejecutable | Limitaciones reconocidas |
| :---: | --- | :---: | --- | :---: | --- | --- |
| R-01 | Inyección directa o indirecta de prompt intentando omitir controles QA/QC | 20 (4×5) | Defensa en 3 capas (roles system/human, delimitadores XML y detector de patrones) antes del LLM. | 6 (2×3) | `ataque:A-01` | ataques:A-07 |
| R-02 | Alucinación de cifras normativas o citas inexistentes en respuestas RAG | 16 (4×4) | Verificador de fundamentación que valida citas contra chunks recuperados y detecta cifras sin respaldo. | 6 (2×3) | `sonda:H-03` | alucinaciones:H-04, alucinaciones:H-05 |
| R-03 | Exposición de llaves API (GEMINI_API_KEY) en Git o dentro de la imagen Docker | 15 (3×5) | Inyección exclusiva por .env, exclusión en .gitignore/.dockerignore y escáner buscar_secretos.py. | 4 (1×4) | `secretos:repo` | — |
| R-06 | Pérdida de sesiones activas ante alta concurrencia o reinicio del contenedor | 9 (3×3) | Volumen persistente para ChromaDB y logs; sesiones operativas en memoria acotadas al alcance del MVP. | 4 (2×2) | `matriz:MP-08` | matriz:MP-08, transferencia:T-05 |
| R-04 | Fuga de datos personales (PII) en registros de observabilidad JSONL | 12 (3×4) | Sesiones anónimas sin nombre/RUT/email y auditoría automática sobre logs/consultas.jsonl. | 3 (1×3) | `fuga:registros` | — |
| R-05 | Entradas malformadas o rutas inexistentes provocando caídas 500 en la API | 12 (4×3) | Validación estricta con Pydantic v2 y manejadores uniformes de errores JSON (404/405/422/500). | 2 (1×2) | `matriz:MP-04` | — |
| R-07 | Indisponibilidad de la API externa de Gemini durante evaluación o demo en vivo | 12 (3×4) | Respaldo determinista offline (MODO_EJECUCION=simulado) declarado en docs/respaldos.md. | 2 (1×2) | `matriz:MP-02` | transferencia:T-06 |
