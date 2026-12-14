"""Dobles de prueba deterministas (offline, sin llamadas al LLM) para Core Bloque 43 y Gate 3."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class DocumentoSimulado:
    page_content: str
    metadata: dict = field(default_factory=dict)


class ModeloChatSimulado:
    """Doble determinista compatible con pruebas unitarias sin consumir cuota ni red."""

    def invoke(self, mensajes) -> str:
        texto = str(mensajes)
        if "03_control_calidad_qaqc_insercion.md" in texto:
            return "La tasa mínima de inserción QA/QC es 5% [fuente: 03_control_calidad_qaqc_insercion.md]."
        return "No tengo información suficiente y verificada en los protocolos de exploración."
