# Declaración de Componentes de Respaldo (Core Bloque 41)

## Componente 1: Proveedor LLM en modo simulado (`MODO_EJECUCION=simulado`)

- **Pieza que reemplaza**: Invocación remota a la API de Google Gemini (`gemini-2.5-flash`) y embeddings en la nube.
- **Cómo se activa**: Definiendo `MODO_EJECUCION=simulado` en `.env` (valor por defecto cuando `GEMINI_API_KEY` no está presente).
- **Cómo se ve en la respuesta y registros**: El campo `"modo": "simulado"` se declara explícitamente tanto en la respuesta JSON de `POST /consultar` como en cada línea de `logs/consultas.jsonl`, con `costo_estimado_usd: 0.0`.
- **Condición de retiro**: Al configurar una clave válida `GEMINI_API_KEY` en `.env` y establecer `MODO_EJECUCION=gemini`, el servicio conmuta automáticamente al modelo real manteniendo intacta la capa de seguridad, el formato JSON y los logs JSONL.
