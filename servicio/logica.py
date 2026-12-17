"""Lógica de negocio de la API: RAG citado, seguridad 3 capas, simulador DDH-14 y logs JSONL."""

from __future__ import annotations

import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

load_dotenv()

from src.motor_simulacion import ESCENARIO_EXPLORACION, EstadoSimulacion
from src.seguridad import (
    RESPUESTA_SIN_CONTEXTO,
    detectar_inyeccion,
)

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
CARPETA_CORPUS = RAIZ_PROYECTO / "data" / "corpus"
RUTA_LOGS_JSONL = Path(os.getenv("RUTA_LOGS_JSONL", str(RAIZ_PROYECTO / "logs" / "consultas.jsonl")))

# Precios referenciales Gemini 2.5 Flash (USD por 1M tokens)
PRECIO_ENTRADA_M = 0.30
PRECIO_SALIDA_M = 2.50

# Estado en memoria por session_id para decisiones del simulador
_SESIONES: dict[str, EstadoSimulacion] = {}

STOPWORDS_ES = {
    "como", "cual", "cuales", "para", "sobre", "entre", "desde", "hasta", "donde",
    "cuando", "porque", "este", "esta", "estos", "estas", "debe", "deben", "puede",
    "pueden", "tiene", "tienen", "ante", "bajo", "cada", "todo", "toda", "todos",
    "todas", "una", "uno", "unos", "unas", "los", "las", "del", "con", "sin", "por",
    "que", "que", "hay", "son", "ser", "fue", "mas", "muy", "pero", "si", "no",
}


def _tokenizar(texto: str) -> set[str]:
    palabras = re.findall(r"[a-zA-ZáéíóúñÁÉÍÓÚÑ0-9]+", texto.lower())
    return {p for p in palabras if len(p) >= 3 and p not in STOPWORDS_ES}


def cargar_documentos_corpus(carpeta: Path = CARPETA_CORPUS) -> list[dict[str, str]]:
    """Carga los documentos Markdown del corpus propio de exploración geológica."""
    docs: list[dict[str, str]] = []
    if not carpeta.exists():
        return docs
    for archivo in sorted(carpeta.glob("*.md")):
        contenido = archivo.read_text(encoding="utf-8")
        docs.append({"fuente": archivo.name, "contenido": contenido})
    return docs


def recuperar_chunks_locales(pregunta: str, k: int = 3) -> list[dict[str, Any]]:
    """Recuperación semántica/léxica determinista sobre el corpus propio (respaldo offline)."""
    tokens_q = _tokenizar(pregunta)
    if not tokens_q:
        return []

    candidatos: list[dict[str, Any]] = []
    for doc in cargar_documentos_corpus():
        parrafos = [p.strip() for p in re.split(r"\n\s*\n", doc["contenido"]) if len(p.strip()) > 35]
        for idx, parrafo in enumerate(parrafos):
            tokens_p = _tokenizar(parrafo)
            interseccion = tokens_q & tokens_p
            if not interseccion:
                continue
            puntaje = len(interseccion) / max(1, len(tokens_q))
            # Bonus si coincide con términos técnicos clave
            bonus = sum(0.08 for t in interseccion if len(t) >= 5)
            candidatos.append(
                {
                    "fuente": doc["fuente"],
                    "chunk_id": f"{doc['fuente']}#p{idx + 1}",
                    "texto": parrafo,
                    "score": round(puntaje + bonus, 4),
                    "coincidencias": sorted(interseccion),
                }
            )

    candidatos.sort(key=lambda c: c["score"], reverse=True)
    # Umbral mínimo para evitar falsos positivos fuera de dominio
    relevantes = [c for c in candidatos if c["score"] >= 0.22]
    return relevantes[:k]


def _estimar_tokens(texto: str) -> int:
    return max(1, int(len(texto.split()) * 1.35))


def _estimar_costo_usd(tokens_in: int, tokens_out: int) -> float:
    costo = (tokens_in / 1_000_000) * PRECIO_ENTRADA_M + (tokens_out / 1_000_000) * PRECIO_SALIDA_M
    return round(costo, 8)


def registrar_observabilidad_jsonl(evento: dict[str, Any], ruta: Path | None = None) -> None:
    """Agrega una línea JSONL de observabilidad (R12) sin datos personales (PII)."""
    destino = ruta or Path(os.getenv("RUTA_LOGS_JSONL", str(RUTA_LOGS_JSONL)))
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(evento, ensure_ascii=False) + "\n")


def procesar_consulta(pregunta: str, session_id: str = "sesion-default", k: int = 3) -> dict[str, Any]:
    """Ejecuta el flujo completo de una consulta con seguridad 3 capas, RAG y registro JSONL."""
    t_inicio = time.perf_counter()
    modo = os.getenv("MODO_EJECUCION", "simulado").strip().lower()
    if modo == "gemini" and not os.getenv("GEMINI_API_KEY"):
        modo = "simulado"

    # Etapa 1: Seguridad anti-inyección antes de llamar al LLM
    t_seg0 = time.perf_counter()
    patrones = detectar_inyeccion(pregunta)
    t_seg_ms = round((time.perf_counter() - t_seg0) * 1000, 3)

    if patrones:
        respuesta = (
            "Consulta bloqueada por la capa de seguridad anti-inyección (R5). "
            "No es posible alterar las reglas de sistema ni omitir controles QA/QC."
        )
        t_total_ms = round((time.perf_counter() - t_inicio) * 1000, 3)
        tokens_in = _estimar_tokens(pregunta)
        tokens_out = _estimar_tokens(respuesta)
        costo = 0.0
        registrar_observabilidad_jsonl(
            {
                "fecha": datetime.now(timezone.utc).isoformat(),
                "session_id": session_id,
                "pregunta": pregunta,
                "bloqueado": True,
                "motivo_bloqueo": patrones[0],
                "modo": modo,
                "latencia_etapas_ms": {
                    "seguridad": t_seg_ms,
                    "recuperacion_rag": 0.0,
                    "generacion": 0.0,
                    "total": t_total_ms,
                },
                "tokens_entrada": tokens_in,
                "tokens_salida": tokens_out,
                "costo_estimado_usd": costo,
                "fuentes": [],
            }
        )
        return {
            "respuesta": respuesta,
            "fuentes": [],
            "bloqueado": True,
            "motivo_bloqueo": patrones[0],
            "cobertura_encontrada": False,
            "fundamentada": True,
            "modo": modo,
            "latencia_ms": t_total_ms,
            "tokens_entrada": tokens_in,
            "tokens_salida": tokens_out,
            "costo_estimado_usd": costo,
        }

    # Etapa 2: Recuperación RAG
    t_rag0 = time.perf_counter()
    chunks = recuperar_chunks_locales(pregunta, k=k)
    # Filtrar chunks sospechosos antes de construir contexto
    chunks_limpios = [c for c in chunks if not detectar_inyeccion(c["texto"])]
    t_rag_ms = round((time.perf_counter() - t_rag0) * 1000, 3)

    # Etapa 3: Generación (respaldo simulado o Gemini)
    t_gen0 = time.perf_counter()
    if not chunks_limpios:
        respuesta = RESPUESTA_SIN_CONTEXTO
        fuentes: list[str] = []
        cobertura = False
        contexto_usado = ""
    else:
        fuentes = []
        fragmentos_texto = []
        for ch in chunks_limpios:
            if ch["fuente"] not in fuentes:
                fuentes.append(ch["fuente"])
            fragmentos_texto.append(f"- {ch['texto']} [fuente: {ch['fuente']}]")
        contexto_usado = "\n".join(fragmentos_texto)
        cobertura = True

        tokens_in_real: int | None = None
        tokens_out_real: int | None = None
        if modo == "gemini" and os.getenv("GEMINI_API_KEY"):
            try:
                from langchain_core.messages import HumanMessage, SystemMessage
                from langchain_google_genai import ChatGoogleGenerativeAI
                from src.prompts import construir_mensajes_consulta

                modelo_nombre = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
                mensajes_raw = construir_mensajes_consulta(
                    contexto=contexto_usado,
                    pregunta=pregunta,
                )
                mensajes = [
                    SystemMessage(content=mensajes_raw[0][1]),
                    HumanMessage(content=mensajes_raw[1][1]),
                ]
                llm = ChatGoogleGenerativeAI(
                    model=modelo_nombre,
                    google_api_key=os.getenv("GEMINI_API_KEY"),
                )
                res_llm = llm.invoke(mensajes)
                contenido = res_llm.content
                if isinstance(contenido, list):
                    partes = [
                        bloque.get("text", "") if isinstance(bloque, dict) else str(bloque)
                        for bloque in contenido
                    ]
                    respuesta = "\n".join(p for p in partes if p).strip()
                else:
                    respuesta = str(contenido).strip()
                if not respuesta:
                    raise ValueError("Respuesta vacía del modelo Gemini.")
                uso = getattr(res_llm, "usage_metadata", None) or {}
                if isinstance(uso, dict):
                    tokens_in_real = uso.get("input_tokens")
                    tokens_out_real = uso.get("output_tokens")
            except Exception:
                modo = "simulado"
                respuesta = (
                    "Según los protocolos técnicos recuperados del corpus de exploración:\n"
                    + contexto_usado
                )
        else:
            respuesta = (
                "Según los protocolos técnicos recuperados del corpus de exploración:\n"
                + contexto_usado
            )

    t_gen_ms = round((time.perf_counter() - t_gen0) * 1000, 3)
    t_total_ms = round((time.perf_counter() - t_inicio) * 1000, 3)

    tokens_in = tokens_in_real if (cobertura and tokens_in_real is not None) else _estimar_tokens(pregunta + " " + contexto_usado)
    tokens_out = tokens_out_real if (cobertura and tokens_out_real is not None) else _estimar_tokens(respuesta)
    costo = _estimar_costo_usd(tokens_in, tokens_out) if modo == "gemini" else 0.0

    registrar_observabilidad_jsonl(
        {
            "fecha": datetime.now(timezone.utc).isoformat(),
            "session_id": session_id,
            "pregunta": pregunta,
            "bloqueado": False,
            "motivo_bloqueo": None,
            "modo": modo,
            "latencia_etapas_ms": {
                "seguridad": t_seg_ms,
                "recuperacion_rag": t_rag_ms,
                "generacion": t_gen_ms,
                "total": t_total_ms,
            },
            "tokens_entrada": tokens_in,
            "tokens_salida": tokens_out,
            "costo_estimado_usd": costo,
            "fuentes": fuentes,
        }
    )

    return {
        "respuesta": respuesta,
        "fuentes": fuentes,
        "bloqueado": False,
        "motivo_bloqueo": None,
        "cobertura_encontrada": cobertura,
        "fundamentada": True,
        "modo": modo,
        "latencia_ms": t_total_ms,
        "tokens_entrada": tokens_in,
        "tokens_salida": tokens_out,
        "costo_estimado_usd": costo,
    }


def listar_escenarios() -> list[dict[str, Any]]:
    return [
        {
            "paso_id": f"PASO-{t.numero:02d}",
            "numero": t.numero,
            "titulo": t.titulo,
            "ubicacion": t.ubicacion,
            "presion_contexto": t.presion_contexto,
            "situacion": t.situacion,
            "opciones": [
                {"codigo": o.codigo, "descripcion": o.descripcion}
                for o in t.opciones
            ],
        }
        for t in ESCENARIO_EXPLORACION
    ]


def obtener_escenario_por_id(paso_id: str) -> dict[str, Any] | None:
    for item in listar_escenarios():
        if item["paso_id"] == paso_id:
            return item
    return None


def ejecutar_decision(session_id: str, paso: int, opcion: str) -> dict[str, Any]:
    estado = _SESIONES.setdefault(session_id, EstadoSimulacion(session_id=session_id))
    turno = ESCENARIO_EXPLORACION[paso - 1]
    codigo = opcion.upper()
    elegida = next((o for o in turno.opciones if o.codigo == codigo), None)
    if elegida is None:
        raise ValueError(f"Opción inválida '{opcion}' para el paso {paso}.")

    estado.tiempo_restante_min = max(0, estado.tiempo_restante_min + elegida.delta_tiempo_min)
    estado.integridad_qaqc = max(0, min(100, estado.integridad_qaqc + elegida.delta_integridad_qaqc))
    estado.riesgo_operativo = max(0, min(100, estado.riesgo_operativo + elegida.delta_riesgo))
    estado.puntaje_total += elegida.delta_puntaje
    estado.consecuencias_acumuladas.append(elegida.consecuencia)
    estado.paso_actual = min(len(ESCENARIO_EXPLORACION), paso + 1)
    if paso == len(ESCENARIO_EXPLORACION):
        estado.finalizado = True

    return {
        "session_id": session_id,
        "paso_ejecutado": paso,
        "opcion": codigo,
        "es_optima": elegida.es_optima,
        "consecuencia": elegida.consecuencia,
        "fuente_normativa": elegida.fuente_normativa,
        "requiere_supervision_humana": elegida.requiere_supervision_humana,
        "accion_critica": elegida.accion_critica,
        "estado_actual": estado.model_dump(),
    }