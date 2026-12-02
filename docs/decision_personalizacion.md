# Decisión de Personalización — Motor de Simulación Operativa (Geología de Exploración y QA/QC)

## 1. El problema
El motor de simulación operativa para educación superior técnico-profesional y capacitación en minería debe evaluar decisiones bajo presión en logueo DDH, corte half-core, control QA/QC y seguridad en alta cordillera, entregando andamiaje progresivo con respaldo normativo verificable. Un modelo base por sí solo no conoce los protocolos internos vigentes de cada faena (umbrales de CRM, tasas de blancos, procedimientos de cadena de custodia) y puede variar el formato de su retroalimentación.

## 2. Resultado del método de decisión
- **RAG:** 5 puntos
- **PEFT:** 5 puntos
- **Fine-tuning completo:** 1 puntos

**Empate detectado entre:** RAG, PEFT

### Análisis de sensibilidad (inversión de un criterio a la vez)
- `informacion_cambia_seguido` -> `False`: ['PEFT'] [CAMBIA]
- `problema_de_formato_o_tono` -> `False`: ['RAG'] [CAMBIA]
- `dataset_grande_y_de_calidad` -> `True`: ['PEFT'] [CAMBIA]
- `presupuesto_limitado_o_iterar_rapido` -> `False`: ['PEFT'] [CAMBIA]
- `necesita_multiples_variantes` -> `False`: ['RAG'] [CAMBIA]

## 3. Técnica elegida y por qué
**Estrategia elegida: RAG como arquitectura primaria (Gate 2), con PEFT planificado como complemento opcional en una fase posterior.** Aunque el método arrojó un empate de 5 puntos entre **RAG** y **PEFT**, el criterio de costo de datos, velocidad de actualización y trazabilidad inclina la decisión hacia RAG como base indispensable: los protocolos de exploración, listas de CRM certificados y normas de seguridad cambian por campaña y exigen citación verificable (`[fuente: ...]`), algo que PEFT no garantiza por sí solo. El fine-tuning completo (1 punto) se descarta por costo de cómputo y falta de un dataset masivo etiquetado; el soft-prompting se descarta porque la API gestionada de Gemini no lo expone.

## 4. Qué se necesita para ejecutarla (estimación cuantitativa)
- **Para RAG (implementado en Gate 2):** Ya están indexados **6 protocolos técnicos** (`data/corpus/01..06*.md`) y **12 preguntas de evaluación** etiquetadas antes de correr el retriever. Para pasar a piloto institucional en educación técnico-profesional, faltarían **14 protocolos adicionales** (muestreo RC, seguridad en sondaje de aire reverso, normativa ambiental de lodos y protocolos de laboratorio) para completar un corpus base de **20 documentos**, con actualización incremental mediante IDs explícitos (tiempo estimado de curación e indexación: ~6 horas de especialista geológico).
- **Para complemento futuro con PEFT (opcional en Gate 3 / producción):** Hoy contamos con **0 ejemplos etiquetados** en producción; para afinar un adaptador `ADAPTER_SIZE_FOUR` que estandarice el tono y formato JSON del andamiaje de 3 niveles se necesitarían al menos **200 ejemplos revisados** (40 por cada tipo de decisión operativa). A 5 minutos por ejemplo más 20 % de doble revisión (2 min/ejemplo), el etiquetado demanda **18 horas humanas**.
