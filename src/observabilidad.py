"""Observabilidad y trazabilidad estructurada (Bloque 31 / Gate 2).

Garantiza:
- Logs en formato JSON de una sola línea por evento.
- Correlación por consulta mediante `trace_id` aislado con `contextvars`.
- Cero PII ni contenido crudo sensible en los logs: registra únicamente
  longitudes, conteos y huellas SHA-256 truncadas.
- Callback de LangChain (`HandlerDeTrazabilidad`) compatible con cadenas RAG.
"""

from __future__ import annotations

import contextvars
import hashlib
import json
import logging
import sys
import uuid
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

trace_id_var: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "trace_id", default=None
)


def generar_huella(texto: str) -> str:
    """Devuelve una huella SHA-256 truncada (12 chars) sin exponer el contenido."""
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def nuevo_trace_id(prefijo: str = "trace") -> str:
    """Genera un identificador único por consulta/turno."""
    return f"{prefijo}-{uuid.uuid4().hex[:8]}"


class JsonFormatter(logging.Formatter):
    """Formateador JSON que inyecta automáticamente el trace_id del contexto activo."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "msg": record.getMessage(),
            "trace_id": trace_id_var.get(),
        }
        if hasattr(record, "extra_data") and isinstance(record.extra_data, dict):
            payload.update(record.extra_data)
        return json.dumps(payload, ensure_ascii=False)


def configurar_logger(
    nombre: str = "simulador_rag",
    archivo_log: str | None = "logs/rag_logs.jsonl",
) -> logging.Logger:
    """Configura logger JSON hacia stdout y archivo rotativo (sin texto crudo)."""
    logger = logging.getLogger(nombre)
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    consola = logging.StreamHandler(sys.stdout)
    consola.setFormatter(JsonFormatter())
    logger.addHandler(consola)

    if archivo_log:
        ruta = Path(archivo_log)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        archivo_handler = RotatingFileHandler(
            ruta, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
        )
        archivo_handler.setFormatter(JsonFormatter())
        logger.addHandler(archivo_handler)

    # Mantener propagate=True permite que pytest (caplog) audite los eventos.
    logger.propagate = True
    return logger


logger = configurar_logger()


def emitir_evento(
    auditoria: list[dict[str, Any]],
    nombre: str,
    nivel: str = "INFO",
    **campos: Any,
) -> dict[str, Any]:
    """Emite un evento estructurado en JSON y lo agrega a la traza de auditoría."""
    registro = {
        "evento": nombre,
        "trace_id": trace_id_var.get(),
        **campos,
    }
    log_fn = logger.warning if nivel.upper() == "WARNING" else logger.info
    log_fn(nombre, extra={"extra_data": {"evento": nombre, **campos}})
    auditoria.append(registro)
    return registro


def registrar_consumo(
    auditoria: list[dict[str, Any]],
    usage_metadata: dict[str, Any] | None,
) -> dict[str, Any]:
    """Registra el consumo de tokens de una llamada al LLM de forma segura."""
    uso = usage_metadata or {}
    return emitir_evento(
        auditoria,
        "consumo_llm",
        input_tokens=uso.get("input_tokens"),
        output_tokens=uso.get("output_tokens"),
        total_tokens=uso.get("total_tokens"),
    )


try:
    from langchain_core.callbacks import BaseCallbackHandler

    class HandlerDeTrazabilidad(BaseCallbackHandler):
        """Callback de LangChain que registra etapas sin exponer texto crudo."""

        def on_chain_start(
            self,
            serialized: dict[str, Any],
            inputs: dict[str, Any],
            *,
            run_id: Any,
            parent_run_id: Any = None,
            **kwargs: Any,
        ) -> None:
            if parent_run_id is None:
                logger.info(
                    "inicio_cadena",
                    extra={"extra_data": {"evento": "inicio_cadena", "root_run_id": str(run_id)}},
                )

        def on_retriever_start(
            self,
            serialized: dict[str, Any],
            query: str,
            *,
            run_id: Any,
            parent_run_id: Any = None,
            metadata: dict[str, Any] | None = None,
            **kwargs: Any,
        ) -> None:
            logger.info(
                "retriever_start",
                extra={
                    "extra_data": {
                        "evento": "retriever_start",
                        "run_id": str(run_id),
                        "parent_run_id": str(parent_run_id),
                        "query_len": len(query),
                        "query_hash": generar_huella(query),
                    }
                },
            )

        def on_retriever_end(
            self,
            documents: list[Any],
            *,
            run_id: Any,
            parent_run_id: Any = None,
            **kwargs: Any,
        ) -> None:
            huellas = [generar_huella(d.page_content) for d in documents]
            logger.info(
                "retriever_end",
                extra={
                    "extra_data": {
                        "evento": "retriever_end",
                        "n_documentos": len(documents),
                        "huellas_docs": huellas,
                    }
                },
            )

        def on_llm_end(
            self,
            response: Any,
            *,
            run_id: Any,
            parent_run_id: Any = None,
            **kwargs: Any,
        ) -> None:
            try:
                texto = response.generations[0][0].text
            except (AttributeError, IndexError):
                texto = ""
            logger.info(
                "llm_end",
                extra={
                    "extra_data": {
                        "evento": "llm_end",
                        "chars_respuesta": len(texto),
                        "respuesta_hash": generar_huella(texto),
                    }
                },
            )

except ImportError:  # Permite importar funciones puras de observabilidad sin langchain_core

    class HandlerDeTrazabilidad:  # type: ignore[no-redef]
        """Marcador cuando langchain_core no está instalado en el entorno."""

        pass
