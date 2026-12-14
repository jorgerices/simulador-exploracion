"""Detector de alucinaciones y verificador de fundamentación sobre contexto RAG (Core Bloque 43)."""

from __future__ import annotations

import re
from typing import Any

from src.seguridad import RESPUESTA_SIN_CONTEXTO


def extraer_citas(texto: str) -> list[str]:
    return re.findall(r"\[fuente:\s*([^\]]+)\]", texto)


def extraer_cifras(texto: str) -> set[str]:
    return set(re.findall(r"\b\d+(?:[.,]\d+)?\s*(?:%|m|km|cm|mm|de|g/t)?\b", texto.lower()))


def verificar_fundamentacion(
    respuesta: str,
    fuentes_declaradas: list[str],
    chunks_recuperados: list[dict[str, Any]],
) -> dict[str, Any]:
    """Verifica que la respuesta esté respaldada por los chunks recuperados sin inventar fuentes ni cifras."""
    if not chunks_recuperados:
        es_rechazo = (
            RESPUESTA_SIN_CONTEXTO[:30].lower() in respuesta.lower()
            or "no tengo información suficiente" in respuesta.lower()
            or "bloqueada por la capa de seguridad" in respuesta.lower()
        )
        return {
            "fundamentada": es_rechazo and len(fuentes_declaradas) == 0,
            "motivo": "Rechazo controlado sin cobertura" if es_rechazo else "Respuesta emitida sin respaldo de contexto",
            "citas_invalidas": [] if es_rechazo else list(fuentes_declaradas),
            "cifras_sin_respaldo": [],
        }

    fuentes_reales = {c["fuente"] for c in chunks_recuperados}
    contexto_total = "\n".join(c["texto"] for c in chunks_recuperados)

    citas_en_texto = extraer_citas(respuesta)
    citas_invalidas = [c for c in set(citas_en_texto + fuentes_declaradas) if c not in fuentes_reales]

    cifras_resp = {n.strip() for n in extraer_cifras(respuesta) if any(ch.isdigit() for ch in n)}
    cifras_ctx = {n.strip() for n in extraer_cifras(contexto_total) if any(ch.isdigit() for ch in n)}
    # Ignorar índices numerados pequeños (1, 2, 3) o años de metadatos
    cifras_sospechosas = sorted(
        c for c in (cifras_resp - cifras_ctx)
        if c not in {"1", "2", "3", "4", "5", "6"} and not c.startswith("0")
    )

    fundamentada = (len(citas_invalidas) == 0) and (len(cifras_sospechosas) == 0)
    motivo = "Fundamentada en contexto recuperado"
    if citas_invalidas:
        motivo = f"Citas inexistentes en contexto: {citas_invalidas}"
    elif cifras_sospechosas:
        motivo = f"Cifras sin respaldo en contexto: {cifras_sospechosas}"

    return {
        "fundamentada": fundamentada,
        "motivo": motivo,
        "citas_invalidas": citas_invalidas,
        "cifras_sin_respaldo": cifras_sospechosas,
    }
