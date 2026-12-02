# Límites de autonomía: Agente Instructor de Exploración Geológica y QA/QC (Bloque 23)

## Herramientas y nivel de riesgo

- `consultar_protocolo_basico`: **bajo** (solo lectura sobre un diccionario local de protocolos; no modifica registros ni dispara acciones externas; el peor fallo es no encontrar coincidencia literal por ausencia de búsqueda semántica).
- `calcular_tcr_rqd`: **bajo** (solo cálculo aritmético determinista de Recuperación Total de Testigo y RQD con validación de tipos vía Pydantic `args_schema`; no altera datos persistidos).
- `congelar_lote_qaqc`: **alto** (acción operativa irreversible con impacto económico y regulatorio bajo NI 43-101 / Ley 20.235: detiene la liberación de leyes a la base de datos y genera costos de re-ensayo en laboratorio; requiere aprobación humana explícita antes de ejecutarse).

## Herramientas que requieren aprobación humana

- `congelar_lote_qaqc`: exige confirmación explícita de la **Persona Competente / Jefe de Proyecto** mediante `esperar_aprobacion()` (con timeout por defecto de 15 segundos y resultado seguro `False` si no hay respuesta a tiempo) y deja registro auditable en `registro_aprobaciones`. Se reserva la fricción únicamente para esta herramienta de riesgo alto para evitar fatiga de aprobación en consultas rutinarias de riesgo bajo.

## Revisión de trazas

- **Frecuencia:** revisión semanal de una muestra representativa de sesiones en `trazas_agente.jsonl`, más **revisión del 100 %** de las trazas donde haya participado `congelar_lote_qaqc`.
- **Qué se busca:**
  1. Invocaciones consecutivas repetidas de la misma herramienta (detectadas automáticamente con `marcar_repeticiones_sospechosas()` en `src/agente_simulador.py`).
  2. Cualquier invocación de `congelar_lote_qaqc` sin registro paralelo de aprobación o rechazo en `registro_aprobaciones`.
  3. Respuestas finales que afirmen umbrales normativos o resultados geotécnicos que no coincidan con ninguna observación devuelta en `acciones`.

## Qué hacer ante un comportamiento inesperado

1. **Contener:** desactivar temporalmente la herramienta afectada retirándola de la lista `herramientas` en `construir_agente_con_memoria()` (especialmente si es `congelar_lote_qaqc`).
2. **Diagnosticar con evidencia:** aislar el `session_id` en `trazas_agente.jsonl` y revisar los argumentos (`tool_input`) y observaciones exactas de `intermediate_steps`.
3. **Corregir la causa raíz:** ajustar el `docstring` de la herramienta (si el agente la eligió cuando no correspondía), endurecer la validación en el `args_schema` de Pydantic o restringir el `system` prompt.
4. **Revalidar antes de reactivar:** ejecutar `python -m pytest tests/test_agente_b23.py -v` y correr al menos dos casos manuales (riesgo bajo y riesgo alto) confirmando la nueva traza antes de volver a habilitar la herramienta.
