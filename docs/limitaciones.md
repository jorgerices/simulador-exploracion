# Inventario de Limitaciones Conocidas (Core Bloque 45)

| ID | Limitación | Riesgo | Origen | Impacto | Plan de mejora |
| --- | --- | --- | --- | --- | --- |
| LIM-01 | Sesiones del simulador almacenadas en memoria RAM (sin Redis) | R-06 | matriz:MP-08 | Al reiniciar el contenedor se reinician las sesiones activas | Persistir sesiones en SQLite o Redis en versión v2 |
| LIM-02 | En equipo limpio sin Docker Desktop solo corre la suite local sin contenedores | R-06 | transferencia:T-05 | No se puede verificar red interna entre contenedores sin Docker | Documentar instalación paso a paso de Docker Desktop |
| LIM-03 | Ofuscación leetspeak o con homoglifos escapa al filtro regex de prompt injection | R-01 | ataques:A-07 | Un atacante avanzado podría evadir el filtro léxico previo | Incorporar normalizador Unicode y clasificador semántico |
| LIM-04 | Contradicciones semánticas sutiles sin cifras escapan al detector léxico | R-02 | alucinaciones:H-04 | Inversión de orden temporal sin números podría no ser marcada | Agregar verificación NLI / juez LLM secundario |
| LIM-05 | Inferencias multicriterio entre varios documentos no se validan automáticamente | R-02 | alucinaciones:H-05 | Conclusiones combinadas requieren revisión docente | Incorporar verificación por grafo de citas multi-documento |
| LIM-06 | Modo simulado entrega respuestas extractivas sin síntesis generativa de Gemini | R-07 | transferencia:T-06 | Menor fluidez conversacional cuando no hay `GEMINI_API_KEY` | Configurar `GEMINI_API_KEY` y `MODO_EJECUCION=gemini` en `.env` |
