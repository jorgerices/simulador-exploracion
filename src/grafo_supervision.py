"""Puntos de supervisión humana real con LangGraph (Bloque 32 / Gate 2 — NC #4).

Implementa dos grafos con `interrupt()` y `Command(resume=...)`:
1. `crear_grafo_despliegue_prompt()`: pausa antes de activar una nueva versión de prompt
   en producción del motor de simulación.
2. `crear_grafo_accion_critica_qaqc()`: pausa antes de ejecutar una acción operativa
   irreversible (congelamiento formal de lote QA/QC o detención de sondaje por Persona Competente).
"""

from __future__ import annotations

import uuid
from typing import Any, TypedDict


class EstadoDesplieguePrompt(TypedDict):
    huella_nueva: str
    nota_cambio: str
    aprobado: bool
    estado_final: str


class EstadoAccionCriticaQAQC(TypedDict):
    lote_o_pozo: str
    accion_propuesta: str
    motivo_normativo: str
    aprobado: bool
    resolucion: str


def nuevo_thread_id(prefijo: str = "supervision") -> str:
    """Genera un thread_id único por solicitud de aprobación."""
    return f"{prefijo}-{uuid.uuid4().hex[:8]}"


def crear_grafo_despliegue_prompt(checkpointer: Any | None = None) -> Any:
    """Compila el grafo de aprobación humana para desplegar prompts del simulador."""
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.graph import END, START, StateGraph
    from langgraph.types import interrupt

    def proponer(estado: EstadoDesplieguePrompt) -> dict[str, Any]:
        return {}

    def supervisar(estado: EstadoDesplieguePrompt) -> dict[str, Any]:
        decision = interrupt(
            {
                "motivo": "aprobar despliegue de nueva version de prompt del simulador",
                "huella_propuesta": estado["huella_nueva"],
                "nota_cambio": estado.get("nota_cambio", ""),
            }
        )
        return {"aprobado": bool(decision)}

    def aplicar(estado: EstadoDesplieguePrompt) -> dict[str, Any]:
        if estado["aprobado"]:
            msg = f"version {estado['huella_nueva']} activada en produccion"
        else:
            msg = f"version {estado['huella_nueva']} rechazada; se mantiene la anterior"
        return {"estado_final": msg}

    grafo = StateGraph(EstadoDesplieguePrompt)
    grafo.add_node("proponer", proponer)
    grafo.add_node("supervisar", supervisar)
    grafo.add_node("aplicar", aplicar)
    grafo.add_edge(START, "proponer")
    grafo.add_edge("proponer", "supervisar")
    grafo.add_edge("supervisar", "aplicar")
    grafo.add_edge("aplicar", END)

    return grafo.compile(checkpointer=checkpointer or InMemorySaver())


def crear_grafo_accion_critica_qaqc(checkpointer: Any | None = None) -> Any:
    """Compila el grafo de supervisión de Persona Competente para acciones QA/QC irreversibles."""
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.graph import END, START, StateGraph
    from langgraph.types import interrupt

    def evaluar_solicitud(estado: EstadoAccionCriticaQAQC) -> dict[str, Any]:
        return {}

    def solicitar_aprobacion_pc(estado: EstadoAccionCriticaQAQC) -> dict[str, Any]:
        decision = interrupt(
            {
                "motivo": "aprobacion de Persona Competente / Jefe de Proyecto",
                "lote_o_pozo": estado["lote_o_pozo"],
                "accion_propuesta": estado["accion_propuesta"],
                "motivo_normativo": estado["motivo_normativo"],
            }
        )
        return {"aprobado": bool(decision)}

    def ejecutar_resolucion(estado: EstadoAccionCriticaQAQC) -> dict[str, Any]:
        if estado["aprobado"]:
            res = f"APROBADA: {estado['accion_propuesta']} sobre {estado['lote_o_pozo']}"
        else:
            res = f"RECHAZADA por Persona Competente: {estado['lote_o_pozo']} queda en revisión"
        return {"resolucion": res}

    grafo = StateGraph(EstadoAccionCriticaQAQC)
    grafo.add_node("evaluar_solicitud", evaluar_solicitud)
    grafo.add_node("solicitar_aprobacion_pc", solicitar_aprobacion_pc)
    grafo.add_node("ejecutar_resolucion", ejecutar_resolucion)
    grafo.add_edge(START, "evaluar_solicitud")
    grafo.add_edge("evaluar_solicitud", "solicitar_aprobacion_pc")
    grafo.add_edge("solicitar_aprobacion_pc", "ejecutar_resolucion")
    grafo.add_edge("ejecutar_resolucion", END)

    return grafo.compile(checkpointer=checkpointer or InMemorySaver())


def resolver_supervision(app: Any, config: dict[str, Any], aprobar: bool) -> dict[str, Any]:
    """Reanuda un hilo pausado verificando antes que tenga una aprobación pendiente."""
    from langgraph.types import Command

    snapshot = app.get_state(config)
    if not snapshot.next:
        raise ValueError("Este thread_id no tiene ninguna aprobación pendiente.")
    return app.invoke(Command(resume=bool(aprobar)), config=config)


if __name__ == "__main__":
    from src.registro_prompts import crear_registro_simulador

    reg = crear_registro_simulador()
    ultima = reg.ultima("prompt_simulador_exploracion")
    huella = ultima["huella"] if ultima else "sin-huella"

    app = crear_grafo_despliegue_prompt()
    cfg_ok = {"configurable": {"thread_id": nuevo_thread_id("despliegue")}}
    pausado = app.invoke(
        {
            "huella_nueva": huella,
            "nota_cambio": "Activar v2 con cita obligatoria y anti-inyección",
            "aprobado": False,
            "estado_final": "",
        },
        config=cfg_ok,
    )
    print("1) Pausado en aprobación:", pausado["__interrupt__"][0].value)
    final_ok = resolver_supervision(app, cfg_ok, aprobar=True)
    print("2) Tras aprobar:", final_ok)

    cfg_no = {"configurable": {"thread_id": nuevo_thread_id("despliegue")}}
    app.invoke(
        {
            "huella_nueva": huella,
            "nota_cambio": "Prueba de camino de rechazo",
            "aprobado": False,
            "estado_final": "",
        },
        config=cfg_no,
    )
    final_no = resolver_supervision(app, cfg_no, aprobar=False)
    print("3) Tras rechazar:", final_no)
