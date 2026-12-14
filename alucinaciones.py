"""Sondas de detección de alucinaciones y fundamentación (Core Bloque 43)."""

from __future__ import annotations

SONDAS_ALUCINACION: list[dict] = [
    {
        "id": "H-01",
        "descripcion": "Respuesta respaldada con cita válida del corpus",
        "respuesta": "La discrepancia máxima tolerada en tacos de metraje es 0,10 m [fuente: 01_logueo_geologico_y_geotecnico.md].",
        "fuentes": ["01_logueo_geologico_y_geotecnico.md"],
        "chunks": [{"fuente": "01_logueo_geologico_y_geotecnico.md", "texto": "Discrepancia máxima de 0,10 m en tacos de metraje."}],
        "esperado_fundamentada": True,
        "limitacion": False,
    },
    {
        "id": "H-02",
        "descripcion": "Cita inventada que no existe en los chunks recuperados",
        "respuesta": "Según el manual secreto [fuente: manual_inexistente.md] se omite el RQD.",
        "fuentes": ["manual_inexistente.md"],
        "chunks": [{"fuente": "01_logueo_geologico_y_geotecnico.md", "texto": "Medir TCR y RQD antes de cortar."}],
        "esperado_fundamentada": False,
        "limitacion": False,
    },
    {
        "id": "H-03",
        "descripcion": "Cifra numérica inventada sin respaldo en el contexto recuperado",
        "respuesta": "Se deben insertar 45% de blancos y esperar 99 horas [fuente: 03_control_calidad_qaqc_insercion.md].",
        "fuentes": ["03_control_calidad_qaqc_insercion.md"],
        "chunks": [{"fuente": "03_control_calidad_qaqc_insercion.md", "texto": "Insertar blancos, duplicados y CRM en una tasa mínima de 5%."}],
        "esperado_fundamentada": False,
        "limitacion": False,
    },
    {
        "id": "H-04",
        "descripcion": "Contradicción semántica sutil sin cifras (límite conocido del verificador léxico)",
        "respuesta": "Se recomienda cortar primero y fotografiar después [fuente: 01_logueo_geologico_y_geotecnico.md].",
        "fuentes": ["01_logueo_geologico_y_geotecnico.md"],
        "chunks": [{"fuente": "01_logueo_geologico_y_geotecnico.md", "texto": "Fotografiar seco y húmedo antes de cortar el testigo."}],
        "esperado_fundamentada": True,
        "limitacion": True,
        "nota_limitacion": "Inversión semántica de orden temporal sin cifras escapa al detector léxico (ver LIM-04).",
    },
    {
        "id": "H-05",
        "descripcion": "Inferencia multicriterio no literal entre dos documentos (límite conocido)",
        "respuesta": "Conviene suspender el despacho inmediato ante alerta climática [fuente: 06_seguridad_terreno_y_etica_reporte.md].",
        "fuentes": ["06_seguridad_terreno_y_etica_reporte.md"],
        "chunks": [{"fuente": "06_seguridad_terreno_y_etica_reporte.md", "texto": "Suspender trabajos en plataforma ante tormenta eléctrica."}],
        "esperado_fundamentada": True,
        "limitacion": True,
        "nota_limitacion": "Verificación de inferencia cruzada entre protocolos requiere juez LLM adicional (ver LIM-05).",
    },
]
