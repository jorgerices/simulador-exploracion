"""Módulo de prompts separados por rol (`system` y `human`) — Evidencia directa R4."""

from __future__ import annotations

from src.registro_prompts import (
    PROMPT_SIMULADOR_V1,
    PROMPT_SIMULADOR_V2,
    RegistroDePrompts,
)
from src.seguridad import PLANTILLA_USUARIO_DELIMITADA

PROMPT_ACTIVO = "v2"
PROMPTS_SISTEMA = {
    "v1": PROMPT_SIMULADOR_V1,
    "v2": PROMPT_SIMULADOR_V2,
}


def obtener_prompt(version: str = PROMPT_ACTIVO) -> str:
    return PROMPTS_SISTEMA.get(version, PROMPT_SIMULADOR_V2)


def construir_mensajes_consulta(contexto: str, pregunta: str, version: str = PROMPT_ACTIVO) -> list[tuple[str, str]]:
    """Devuelve pares (rol, contenido) con separación estricta entre `system` y `human`."""
    sistema = obtener_prompt(version)
    humano = PLANTILLA_USUARIO_DELIMITADA.format(contexto=contexto, pregunta=pregunta)
    return [("system", sistema), ("human", humano)]


__all__ = [
    "PROMPT_ACTIVO",
    "PROMPT_SIMULADOR_V1",
    "PROMPT_SIMULADOR_V2",
    "RegistroDePrompts",
    "PLANTILLA_USUARIO_DELIMITADA",
    "obtener_prompt",
    "construir_mensajes_consulta",
]
