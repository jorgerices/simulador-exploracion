"""Agente de Exploración Geológica con herramientas, memoria y límites de autonomía (Bloque 23 / U2.4).

En esta etapa (previa a RAG en U2.5), la consulta de protocolos se apoya en un
diccionario básico en memoria (`PROTOCOLOS_BASICOS`). En el Bloque 28 este
diccionario se reemplaza por recuperación semántica con Chroma.
"""

from __future__ import annotations

import json
import os
import queue
import threading
from datetime import datetime, timezone
from typing import Any

from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

# --- Diccionario básico en memoria (pre-RAG; será reemplazado en U2.5) ---
PROTOCOLOS_BASICOS: dict[str, str] = {
    "rqd": (
        "Secuencia obligatoria en Core Shack: antes de cortar cualquier testigo DDH, "
        "registrar discrepancias > 0,10 m en tacos, medir TCR y RQD, y fotografiar "
        "en seco y húmedo con escala."
    ),
    "corte": (
        "Corte half-core: respetar siempre contactos litológicos (nunca cruzar roca "
        "estéril y mineralizada), enviar siempre la misma mitad sistemática y limpiar "
        "el disco con ladrillo abrasivo tras zonas de alta ley visual."
    ),
    "qaqc": (
        "Control QA/QC: insertar 15-20 % de controles ciegos (blancos gruesos, CRM y "
        "duplicados). Un CRM fuera de ±3 DE o dos consecutivos fuera de ±2 DE activan "
        "el rechazo y congelamiento obligatorio del lote."
    ),
    "tormenta": (
        "Seguridad en alta cordillera: suspender faena a la intemperie ante tormenta "
        "eléctrica a menos de 15 km o ráfagas sobre 60 km/h. Si el TCR cae bajo 80 %, "
        "cambiar a tubo triple y corridas cortas de 1,5 m."
    ),
}


def consultar_protocolo_diccionario(consulta: str) -> dict[str, Any]:
    """Adaptador pre-RAG para el motor de simulación (busca por palabra clave en diccionario)."""
    texto = consulta.lower()
    for clave, contenido in PROTOCOLOS_BASICOS.items():
        if clave in texto:
            return {
                "respuesta": f"{contenido} [fuente: protocolo_basico:{clave}]",
                "fuentes": [f"protocolo_basico:{clave}"],
            }
    return {
        "respuesta": (
            "No se encontró coincidencia literal en el diccionario básico de protocolos "
            "(limitación esperada previa a RAG)."
        ),
        "fuentes": [],
    }


# --- Auditoría y supervisión humana en consola (Bloque 23) ---
registro_aprobaciones: list[dict[str, Any]] = []


def esperar_aprobacion(mensaje: str, tiempo_limite_segundos: int = 15) -> bool:
    """Espera aprobación humana (s/n) con límite de tiempo; compatible con Windows, macOS y Linux."""
    cola_respuesta: queue.Queue[str] = queue.Queue()

    def pedir_entrada() -> None:
        try:
            texto = input(mensaje)
            cola_respuesta.put(texto.strip().lower())
        except (EOFError, KeyboardInterrupt):
            cola_respuesta.put("")

    hilo = threading.Thread(target=pedir_entrada, daemon=True)
    hilo.start()

    try:
        respuesta = cola_respuesta.get(timeout=tiempo_limite_segundos)
        return respuesta == "s"
    except queue.Empty:
        print("Tiempo de espera agotado. Acción crítica denegada por defecto seguro.")
        return False


def registrar_aprobacion(herramienta: str, argumentos: dict[str, Any], aprobado: bool) -> None:
    """Guarda en memoria cada decisión humana sobre una herramienta de riesgo alto."""
    registro_aprobaciones.append(
        {
            "herramienta": herramienta,
            "argumentos": argumentos,
            "aprobado": aprobado,
            "momento": datetime.now(timezone.utc).isoformat(),
        }
    )


# --- Esquemas Pydantic para herramientas con múltiples argumentos (Bloque 22) ---
class ArgumentosGeotecnia(BaseModel):
    longitud_corrida_m: float = Field(
        gt=0,
        description="Longitud total perforada en la corrida, en metros (ej. 3.0).",
    )
    longitud_recuperada_m: float = Field(
        ge=0,
        description="Longitud total de testigo recuperado en la corrida, en metros.",
    )
    suma_trozos_10cm_m: float = Field(
        ge=0,
        description="Suma de longitudes de fragmentos intactos >= 10 cm, en metros.",
    )


class ArgumentosCongelarLote(BaseModel):
    codigo_lote: str = Field(
        description="Identificador del lote de laboratorio, por ejemplo 'L-204'."
    )
    motivo_qaqc: str = Field(
        description="Motivo técnico de la falla QA/QC, por ejemplo 'CRM fuera de +3,4 DE'."
    )


# --- Lógica pura de herramientas (testeable sin LangChain ni API) ---
def _logica_consultar_protocolo(consulta: str) -> str:
    resultado = consultar_protocolo_diccionario(consulta)
    return resultado["respuesta"]


def _logica_calcular_tcr_rqd(
    longitud_corrida_m: float,
    longitud_recuperada_m: float,
    suma_trozos_10cm_m: float,
) -> str:
    if longitud_corrida_m <= 0:
        return "Error: la longitud de corrida debe ser mayor a 0 metros."
    tcr = min(100.0, (longitud_recuperada_m / longitud_corrida_m) * 100.0)
    rqd = min(100.0, (suma_trozos_10cm_m / longitud_corrida_m) * 100.0)
    alerta = " ALERTA: TCR bajo umbral crítico (80 %), instruir tubo triple y corridas de 1,5 m." if tcr < 80.0 else ""
    return f"TCR = {tcr:.1f}% | RQD = {rqd:.1f}%.{alerta}"


def _logica_congelar_lote(
    codigo_lote: str,
    motivo_qaqc: str,
    aprobador=esperar_aprobacion,
) -> str:
    mensaje = (
        f"[SUPERVISIÓN HUMANA — PERSONA COMPETENTE] El agente propone congelar "
        f"el lote {codigo_lote} y solicitar re-ensayo por '{motivo_qaqc}'. ¿Aprobar? (s/n): "
    )
    aprobado = aprobador(mensaje)
    registrar_aprobacion(
        herramienta="congelar_lote_qaqc",
        argumentos={"codigo_lote": codigo_lote, "motivo_qaqc": motivo_qaqc},
        aprobado=aprobado,
    )
    if not aprobado:
        return f"Congelamiento del lote {codigo_lote} NO aprobado por el supervisor humano."
    return (
        f"Lote {codigo_lote} CONGELADO formalmente y solicitud de re-ensayo emitida "
        f"(motivo: {motivo_qaqc})."
    )


# --- Registro y auditoría de trazas (Bloque 23) ---
def registrar_traza(
    session_id: str,
    entrada: str,
    resultado: dict[str, Any],
    archivo_trazas: str = "trazas_agente.jsonl",
) -> dict[str, Any]:
    """Persiste la traza completa de decisiones del agente en formato JSONL."""
    registro = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "session_id": session_id,
        "entrada": entrada,
        "acciones": [
            {
                "herramienta": accion.tool,
                "argumentos": accion.tool_input,
                "observacion": observacion,
            }
            for accion, observacion in resultado.get("intermediate_steps", [])
        ],
        "respuesta_final": resultado.get("output", ""),
    }
    with open(archivo_trazas, "a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(registro, ensure_ascii=False) + "\n")
    return registro


def marcar_repeticiones_sospechosas(archivo: str = "trazas_agente.jsonl") -> list[str]:
    """Detecta sesiones donde la misma herramienta se invocó dos veces seguidas."""
    hallazgos: list[str] = []
    try:
        with open(archivo, encoding="utf-8") as f:
            registros = [json.loads(linea) for linea in f if linea.strip()]
    except FileNotFoundError:
        return [f"No se encontró '{archivo}'."]

    for registro in registros:
        herramientas = [a["herramienta"] for a in registro.get("acciones", [])]
        for i in range(1, len(herramientas)):
            if herramientas[i] == herramientas[i - 1]:
                hallazgos.append(
                    f"Revisar: {registro['session_id']} usó '{herramientas[i]}' dos veces seguidas"
                )
                break
    return hallazgos


# --- Construcción del agente LangChain con memoria por session_id ---
historiales: dict[str, Any] = {}


def cerrar_sesion(session_id: str) -> None:
    """Limpia el historial en memoria al cerrar una conversación."""
    historiales.pop(session_id, None)


def construir_agente_con_memoria(modelo_nombre: str = "gemini-3.5-flash-lite") -> Any:
    """Arma el agente con 3 herramientas clasificadas por riesgo y memoria por sesión."""
    from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
    from langchain_core.chat_history import InMemoryChatMessageHistory
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_core.runnables import RunnableLambda
    from langchain_core.runnables.history import RunnableWithMessageHistory
    from langchain_core.tools import tool
    from langchain_google_genai import ChatGoogleGenerativeAI

    if not os.getenv("GEMINI_API_KEY"):
        raise ValueError("Falta GEMINI_API_KEY en tu archivo .env.")

    @tool
    def consultar_protocolo_basico(consulta: str) -> str:
        """Consulta el diccionario básico de protocolos de geología y QA/QC (riesgo bajo: solo lectura).
        Usar cuando el operario pregunta por reglas de RQD, corte half-core, QA/QC o tormenta."""
        return _logica_consultar_protocolo(consulta)

    @tool("calcular_tcr_rqd", args_schema=ArgumentosGeotecnia)
    def calcular_tcr_rqd(
        longitud_corrida_m: float,
        longitud_recuperada_m: float,
        suma_trozos_10cm_m: float,
    ) -> str:
        """Calcula recuperación total (TCR) y RQD de una corrida DDH (riesgo bajo: solo cálculo).
        Usar cuando el usuario entrega longitudes de corrida, testigo recuperado y trozos >= 10 cm."""
        return _logica_calcular_tcr_rqd(
            longitud_corrida_m, longitud_recuperada_m, suma_trozos_10cm_m
        )

    @tool("congelar_lote_qaqc", args_schema=ArgumentosCongelarLote)
    def congelar_lote_qaqc(codigo_lote: str, motivo_qaqc: str) -> str:
        """Congela formalmente un lote de laboratorio y solicita re-ensayo (riesgo alto: irreversible).
        Requiere aprobación humana explícita de la Persona Competente antes de ejecutarse."""
        return _logica_congelar_lote(codigo_lote, motivo_qaqc)

    def obtener_historial(session_id: str) -> InMemoryChatMessageHistory:
        if session_id not in historiales:
            historiales[session_id] = InMemoryChatMessageHistory()
        return historiales[session_id]

    herramientas = [consultar_protocolo_basico, calcular_tcr_rqd, congelar_lote_qaqc]
    modelo = ChatGoogleGenerativeAI(model=modelo_nombre, temperature=0.2)
    prompt_agente = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "Eres un instructor de geología de exploración y QA/QC. "
                "Usa tus herramientas para consultar protocolos, calcular TCR/RQD o "
                "solicitar el congelamiento de lotes fallidos con supervisión humana.",
            ),
            MessagesPlaceholder("chat_history"),
            ("human", "{entrada}"),
            MessagesPlaceholder("agent_scratchpad"),
        ]
    )
    agente = create_tool_calling_agent(modelo, herramientas, prompt_agente)
    ejecutor = AgentExecutor(
        agent=agente,
        tools=herramientas,
        verbose=True,
        return_intermediate_steps=True,
    )
    limpiar_salida = RunnableLambda(
        lambda d: {
            **d,
            "output": d["output"][0]["text"]
            if isinstance(d.get("output"), list)
            else d.get("output"),
        }
    )
    return RunnableWithMessageHistory(
        ejecutor | limpiar_salida,
        obtener_historial,
        input_messages_key="entrada",
        history_messages_key="chat_history",
        output_messages_key="output",
    )


if __name__ == "__main__":
    agente_mem = construir_agente_con_memoria()
    cfg = {"configurable": {"session_id": "geologo_turno_01"}}
    for consulta in [
        "En una corrida de 3.0 m recuperamos 2.1 m y 1.5 m en trozos >= 10 cm. Calcula TCR y RQD.",
        "El CRM del lote L-204 dio +3,4 DE. Congela el lote L-204 por falla de exactitud.",
    ]:
        res = agente_mem.invoke({"entrada": consulta}, cfg)
        print("Respuesta:", res["output"])
        registrar_traza("geologo_turno_01", consulta, res)
    print("Repeticiones sospechosas:", marcar_repeticiones_sospechosas())
