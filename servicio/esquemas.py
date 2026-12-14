"""Modelos Pydantic de entrada, salida y error uniforme para la API FastAPI."""

from __future__ import annotations

from typing import Any
from pydantic import BaseModel, Field, field_validator


class ErrorDetalle(BaseModel):
    codigo: int = Field(..., description="Código de estado HTTP del error.")
    tipo: str = Field(..., description="Categoría estándar del error.")
    mensaje: str = Field(..., description="Descripción legible del problema.")
    detalle: Any = Field(default=None, description="Detalle estructurado adicional.")


class ErrorResponse(BaseModel):
    error: ErrorDetalle


class SaludResponse(BaseModel):
    estado: str = "ok"
    servicio: str = "simulador-exploracion"
    version: str = "1.0.0"
    modo_ejecucion: str = "simulado"
    corpus_documentos: int = 6


class ConsultaRequest(BaseModel):
    pregunta: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Consulta técnica sobre protocolos de logueo DDH, muestreo o QA/QC.",
        examples=["¿Cuál es la tasa mínima de inserción de blancos, duplicados y estándares QA/QC?"],
    )
    session_id: str = Field(
        default="sesion-default",
        min_length=2,
        max_length=64,
        description="Identificador anónimo de sesión operativa (sin PII).",
    )
    k: int = Field(
        default=3,
        ge=1,
        le=6,
        description="Número de fragmentos del corpus a recuperar en RAG.",
    )

    @field_validator("pregunta")
    @classmethod
    def validar_pregunta_no_vacia(cls, v: str) -> str:
        limpio = v.strip()
        if len(limpio) < 3:
            raise ValueError("La pregunta debe tener al menos 3 caracteres útiles (at least 3 characters).")
        return limpio


class ConsultaResponse(BaseModel):
    respuesta: str
    fuentes: list[str]
    bloqueado: bool = False
    motivo_bloqueo: str | None = None
    cobertura_encontrada: bool = True
    fundamentada: bool = True
    modo: str = "simulado"
    latencia_ms: float = 0.0
    tokens_entrada: int = 0
    tokens_salida: int = 0
    costo_estimado_usd: float = 0.0


class DecisionRequest(BaseModel):
    session_id: str = Field(..., min_length=2, max_length=64)
    paso: int = Field(..., ge=1, le=4)
    opcion: str = Field(..., pattern=r"^[ABCabc]$", description="Código de decisión: A, B o C.")


class DecisionResponse(BaseModel):
    session_id: str
    paso_ejecutado: int
    opcion: str
    es_optima: bool
    consecuencia: str
    fuente_normativa: str
    requiere_supervision_humana: bool
    accion_critica: str
    estado_actual: dict[str, Any]
