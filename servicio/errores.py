"""Manejadores globales de errores en formato JSON uniforme para FastAPI."""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


def _construir_error(codigo: int, tipo: str, mensaje: str, detalle=None) -> JSONResponse:
    return JSONResponse(
        status_code=codigo,
        content={
            "error": {
                "codigo": codigo,
                "tipo": tipo,
                "mensaje": mensaje,
                "detalle": detalle,
            }
        },
    )


def registrar_manejadores(app: FastAPI) -> None:
    """Registra manejadores uniformes para 422, 404/405/HTTP y 500."""

    @app.exception_handler(RequestValidationError)
    async def error_validacion(_request: Request, exc: RequestValidationError) -> JSONResponse:
        errores_limpios = []
        for err in exc.errors():
            errores_limpios.append(
                {
                    "campo": ".".join(str(x) for x in err.get("loc", [])),
                    "mensaje": err.get("msg", "Error de validación"),
                    "tipo": err.get("type", "validation_error"),
                }
            )
        resumen = "; ".join(e["mensaje"] for e in errores_limpios)
        return _construir_error(
            codigo=422,
            tipo="validacion_entrada",
            mensaje=f"Datos de entrada inválidos: {resumen}",
            detalle=errores_limpios,
        )

    @app.exception_handler(StarletteHTTPException)
    async def error_http(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
        tipos = {
            400: "solicitud_invalida",
            404: "recurso_no_encontrado",
            405: "metodo_no_permitido",
        }
        tipo = tipos.get(exc.status_code, "error_http")
        mensaje = str(exc.detail) if exc.detail else f"Error HTTP {exc.status_code}"
        return _construir_error(
            codigo=exc.status_code,
            tipo=tipo,
            mensaje=mensaje,
            detalle=None,
        )

    @app.exception_handler(Exception)
    async def error_interno(_request: Request, exc: Exception) -> JSONResponse:
        return _construir_error(
            codigo=500,
            tipo="error_interno",
            mensaje="Ocurrió un error interno procesando la solicitud.",
            detalle=type(exc).__name__,
        )
