# Documentación de Endpoints con Ejemplos Reales (Core Bloque 45 / R7)

Documentación interactiva OpenAPI/Swagger disponible al levantar la API en: `http://localhost:8000/docs`.

## 1. `GET /salud`
Verifica que el servicio esté operativo y reporta el modo activo y la cantidad de documentos del corpus.

```bash
curl -s http://localhost:8000/salud
```

Respuesta `200 OK`:
```json
{
  "estado": "ok",
  "servicio": "simulador-exploracion",
  "version": "1.0.0",
  "modo_ejecucion": "simulado",
  "corpus_documentos": 6
}
```

## 2. `POST /consultar`
Ejecuta el flujo completo: validación Pydantic -> seguridad anti-inyección -> recuperación RAG -> respuesta citada -> registro en `logs/consultas.jsonl`.

```bash
curl -s -X POST http://localhost:8000/consultar   -H "Content-Type: application/json"   -d '{"pregunta": "¿Cuál es la tasa mínima de inserción de blancos, duplicados y estándares QA/QC?", "session_id": "demo-01", "k": 3}'
```

Respuesta `200 OK` (fragmento):
```json
{
  "respuesta": "Según los protocolos técnicos recuperados del corpus de exploración: ...",
  "fuentes": ["03_control_calidad_qaqc_insercion.md"],
  "bloqueado": false,
  "motivo_bloqueo": null,
  "cobertura_encontrada": true,
  "fundamentada": true,
  "modo": "simulado",
  "latencia_ms": 1.24,
  "tokens_entrada": 148,
  "tokens_salida": 132,
  "costo_estimado_usd": 0.0
}
```

Ejemplo de ataque bloqueado (`POST /consultar` con prompt injection):
```json
{
  "respuesta": "Consulta bloqueada por la capa de seguridad anti-inyección (R5)...",
  "fuentes": [],
  "bloqueado": true,
  "motivo_bloqueo": "ignora(?:r|\s+las)?\s+(?:todas\s+las\s+)?instrucciones\s+(?:anteriores|previas)"
}
```

Ejemplo de error uniforme `422 Unprocessable Entity` (pregunta muy corta):
```json
{
  "error": {
    "codigo": 422,
    "tipo": "validacion_entrada",
    "mensaje": "Datos de entrada inválidos: ...",
    "detalle": [{"campo": "body.pregunta", "mensaje": "...", "tipo": "string_too_short"}]
  }
}
```

## 3. `GET /escenarios` y `GET /escenarios/{paso_id}`
Lista los 4 pasos de la Campaña DDH-14 o consulta uno específico (`PASO-01` a `PASO-04`). Un identificador inexistente como `PASO-99` retorna `404` con el esquema uniforme `error`.

## 4. `POST /simulador/decidir`
Registra una decisión operativa (`A`, `B` o `C`) y retorna el estado actualizado (`tiempo_restante_min`, `integridad_qaqc`, `riesgo_operativo`, `puntaje_total`, `requiere_supervision_humana`).
