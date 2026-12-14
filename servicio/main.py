"""Servicio FastAPI del Motor de Simulación Operativa — Exploración Geológica y QA/QC."""

from __future__ import annotations

import os
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path as FastAPIPath

from servicio.errores import registrar_manejadores
from servicio.esquemas import (
    ConsultaRequest,
    ConsultaResponse,
    DecisionRequest,
    DecisionResponse,
    ErrorResponse,
    SaludResponse,
)
from servicio.logica import (
    cargar_documentos_corpus,
    ejecutar_decision,
    listar_escenarios,
    obtener_escenario_por_id,
    procesar_consulta,
)

app = FastAPI(
    title="Motor de Simulación Operativa — Exploración Geológica y QA/QC",
    description=(
        "API FastAPI para entrenamiento operativo en logueo DDH, muestreo y QA/QC "
        "con RAG citado, prevención de prompt injection en 3 capas y observabilidad JSONL."
    ),
    version="1.0.0",
)

registrar_manejadores(app)


@app.get(
    "/salud",
    response_model=SaludResponse,
    summary="Verificar estado de salud de la API",
    tags=["Operación"],
)
def salud() -> SaludResponse:
    modo = os.getenv("MODO_EJECUCION", "simulado")
    return SaludResponse(
        estado="ok",
        servicio="simulador-exploracion",
        version="1.0.0",
        modo_ejecucion=modo,
        corpus_documentos=len(cargar_documentos_corpus()),
    )


@app.post(
    "/consultar",
    response_model=ConsultaResponse,
    responses={422: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
    summary="Consultar protocolos de exploración y QA/QC con RAG y seguridad 3 capas",
    tags=["RAG y Seguridad"],
)
def consultar(payload: ConsultaRequest) -> ConsultaResponse:
    resultado = procesar_consulta(
        pregunta=payload.pregunta,
        session_id=payload.session_id,
        k=payload.k,
    )
    return ConsultaResponse(**resultado)


@app.get(
    "/escenarios",
    summary="Listar los 4 pasos del escenario operativo Campaña DDH-14",
    tags=["Simulador Operativo"],
)
def escenarios() -> dict:
    lista = listar_escenarios()
    return {"total": len(lista), "escenarios": lista}


@app.get(
    "/escenarios/{paso_id}",
    responses={404: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
    summary="Obtener un paso específico del escenario operativo (formato PASO-01)",
    tags=["Simulador Operativo"],
)
def obtener_escenario(
    paso_id: Annotated[str, FastAPIPath(pattern=r"^PASO-\d{2}$", description="Identificador como PASO-01")],
) -> dict:
    escenario = obtener_escenario_por_id(paso_id)
    if escenario is None:
        raise HTTPException(status_code=404, detail=f"Escenario '{paso_id}' no encontrado.")
    return escenario


@app.post(
    "/simulador/decidir",
    response_model=DecisionResponse,
    responses={422: {"model": ErrorResponse}},
    summary="Registrar una decisión operativa del escenario DDH-14",
    tags=["Simulador Operativo"],
)
def decidir(payload: DecisionRequest) -> DecisionResponse:
    resultado = ejecutar_decision(
        session_id=payload.session_id,
        paso=payload.paso,
        opcion=payload.opcion,
    )
    return DecisionResponse(**resultado)
