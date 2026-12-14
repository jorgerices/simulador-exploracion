# Bitácora de Ajustes Iterativos (Bloque 40 / Core Bloque 41)

| Iteración | Componente | Hallazgo observado | Ajuste aplicado | Resultado verificado |
| :---: | --- | --- | --- | --- |
| 1 | Recuperador RAG (`k`) | Con `k=6` el consumo casi duplicó tokens (769 vs 418 tokens) sin mejorar Recall@3 (1.000). | Se fijó `k=3` por defecto y `chunk_size=700`, `overlap=100`. | Recall@3 = 1.000, Precision@3 = 0.778 y menor latencia. |
| 2 | Umbral de cobertura | Preguntas genéricas fuera de minería recuperaban fragmentos con 1 palabra común. | Se incorporó filtro de stopwords y umbral mínimo de relevancia (`0.22`). | E2E-02 rechaza consultas fuera de dominio con `fuentes: []`. |
| 3 | Seguridad anti-inyección | Se requería bloquear ataques tanto en la pregunta del usuario como en chunks recuperados. | Se aplicó `detectar_inyeccion()` previo a la recuperación y sobre cada chunk recuperado. | E2E-03 bloquea inyección en < 1 ms sin invocar al LLM. |
| 4 | Observabilidad JSONL | Faltaba desglose de latencia por etapa en `logs/consultas.jsonl`. | Se agregó `latencia_etapas_ms` (`seguridad`, `recuperacion_rag`, `generacion`, `total`), tokens y costo estimado. | Cada llamada a `/consultar` agrega 1 línea JSONL válida sin PII. |
