"""Servicio RAG y Motor de Simulación Operativa — Gate 2 (Geología de Exploración y QA/QC).

Ejecución rápida (modo simulado, sin costo ni red):
    python servicio_rag.py

Ejecución con API real de Gemini (requiere GEMINI_API_KEY en .env):
    python servicio_rag.py --modo gemini

Modo interactivo (juega los 4 turnos bajo presión con andamiaje RAG y supervisión):
    python servicio_rag.py --interactivo
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from dotenv import load_dotenv

from src.grafo_supervision import (
    crear_grafo_accion_critica_qaqc,
    crear_grafo_despliegue_prompt,
    nuevo_thread_id,
    resolver_supervision,
)
from src.motor_simulacion import MotorSimulacionOperativa
from src.rag_simulador import cargar_o_crear_indice, responder_consulta
from src.registro_latencia import registrar_metrica_consulta
from src.registro_prompts import crear_registro_simulador

load_dotenv()


def ejecutar_demo_gate2(modo: str = "simulado") -> None:
    """Ejecuta la verificación integral exigida por el Gate 2 de punta a punta."""
    vectorstore, estado_indice = cargar_o_crear_indice(modo=modo)

    pregunta = (
        "En el lote L-204 un CRM cayó a +3,4 desviaciones estándar; "
        "¿qué exige el protocolo de QA/QC y ética de reporte?"
    )
    resultado = responder_consulta(
        pregunta=pregunta,
        vectorstore=vectorstore,
        estado_indice=estado_indice,
        k=3,
        modo=modo,
    )
    registrar_metrica_consulta(
        resultado_rag=resultado,
        pregunta_len=len(pregunta),
        k=3,
        modo=modo,
    )

    print("--- Respuesta completa del servicio RAG ---")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    assert resultado["fuentes"], "La respuesta debe citar al menos una fuente."

    print("\n--- Demostración del Motor de Simulación Operativa (Turno 1 + Andamiaje) ---")
    motor = MotorSimulacionOperativa(
        consultar_rag=lambda q: responder_consulta(
            q, vectorstore, estado_indice="indice_reutilizado", k=3, modo=modo
        )
    )
    motor.iniciar_sesion("operario_demo")
    andamiaje_n2 = motor.solicitar_andamiaje("operario_demo", nivel=2)
    print(f"Andamiaje Nivel 2 (fuentes={andamiaje_n2['fuentes']}): {andamiaje_n2['contenido'][:180]}...")
    eval_t1 = motor.evaluar_decision("operario_demo", "A")
    print(
        f"Turno 1 evaluado | Óptima={eval_t1['es_optima']} | "
        f"Puntaje={eval_t1['estado_actualizado']['puntaje_total']} | "
        f"Integridad QA/QC={eval_t1['estado_actualizado']['integridad_qaqc']}"
    )

    print("\n--- Punto de supervisión humana #1: Despliegue de prompt (LangGraph) ---")
    registro = crear_registro_simulador()
    ultima = registro.ultima("prompt_simulador_exploracion")
    huella = ultima["huella"] if ultima else "sin-huella"
    app_prompt = crear_grafo_despliegue_prompt()
    cfg_prompt = {"configurable": {"thread_id": nuevo_thread_id("gate2-prompt")}}
    pausado = app_prompt.invoke(
        {
            "huella_nueva": huella,
            "nota_cambio": "Activar v2 con cita obligatoria y mitigación anti-inyección",
            "aprobado": False,
            "estado_final": "",
        },
        config=cfg_prompt,
    )
    assert "__interrupt__" in pausado, "El grafo debe pausarse en el punto de supervisión."
    print("Pausado, pendiente:", pausado["__interrupt__"][0].value)
    final_prompt = resolver_supervision(app_prompt, cfg_prompt, aprobar=True)
    print("Estado final (prompt):", final_prompt)

    print("\n--- Punto de supervisión humana #2: Congelamiento formal de lote QA/QC ---")
    app_qaqc = crear_grafo_accion_critica_qaqc()
    cfg_qaqc = {"configurable": {"thread_id": nuevo_thread_id("gate2-qaqc")}}
    pausado_qaqc = app_qaqc.invoke(
        {
            "lote_o_pozo": "Lote L-204 (DDH-14)",
            "accion_propuesta": "Congelar lote y ordenar re-ensayo por CRM +3,4 DE",
            "motivo_normativo": "03_control_calidad_qaqc_insercion.md (±3 DE)",
            "aprobado": False,
            "resolucion": "",
        },
        config=cfg_qaqc,
    )
    assert "__interrupt__" in pausado_qaqc
    final_qaqc = resolver_supervision(app_qaqc, cfg_qaqc, aprobar=True)
    print("Estado final (QA/QC):", final_qaqc)
    print("\nProceso terminado sin errores.")


def ejecutar_simulacion_interactiva(modo: str = "simulado") -> None:
    """Interfaz interactiva en consola para entrenar en los 4 turnos bajo presión."""
    vectorstore, _ = cargar_o_crear_indice(modo=modo)
    motor = MotorSimulacionOperativa(
        consultar_rag=lambda q: responder_consulta(
            q, vectorstore, estado_indice="indice_reutilizado", k=3, modo=modo
        )
    )
    session_id = "sesion_consola_01"
    estado = motor.iniciar_sesion(session_id)
    app_qaqc = crear_grafo_accion_critica_qaqc()

    print(f"\n=== {estado.escenario} (modo: {modo}) ===")
    while True:
        turno = motor.obtener_turno_actual(session_id)
        if turno is None:
            break
        est = motor.obtener_estado(session_id)
        print(
            f"\n[Turno {turno.numero}/4] {turno.titulo} | "
            f"Tiempo: {est.tiempo_restante_min} min | QA/QC: {est.integridad_qaqc}% | "
            f"Riesgo: {est.riesgo_operativo}%"
        )
        print(f"Presión: {turno.presion_contexto}")
        print(f"Situación: {turno.situacion}\n")
        for op in turno.opciones:
            print(f"  {op.codigo}) {op.descripcion}")
        print("  P1 / P2 / P3) Solicitar andamiaje (Nivel 1 pista, Nivel 2 norma RAG, Nivel 3 guía)")

        eleccion = input("\nTu decisión (A/B/C o P1/P2/P3): ").strip().upper()
        if eleccion in ("P1", "P2", "P3"):
            nivel = int(eleccion[1])
            ayuda = motor.solicitar_andamiaje(session_id, nivel=nivel)
            print(f"\n[Andamiaje Nivel {nivel}] {ayuda['contenido']}")
            if ayuda["fuentes"]:
                print("Fuentes citadas:", ", ".join(ayuda["fuentes"]))
            continue

        try:
            res = motor.evaluar_decision(session_id, eleccion)
        except ValueError as err:
            print("Entrada inválida:", err)
            continue

        print(f"\nResultado ({'ÓPTIMA' if res['es_optima'] else 'CON ERROR'}): {res['consecuencia']}")
        print(f"Retroalimentación normativa: {res['retroalimentacion_rag']}")
        print("Fuentes:", ", ".join(res["fuentes"]))

        if res["requiere_supervision_humana"]:
            cfg = {"configurable": {"thread_id": nuevo_thread_id("interactivo-qaqc")}}
            app_qaqc.invoke(
                {
                    "lote_o_pozo": f"Turno {turno.numero} — DDH-14",
                    "accion_propuesta": res["accion_critica"],
                    "motivo_normativo": ", ".join(res["fuentes"]),
                    "aprobado": False,
                    "resolucion": "",
                },
                config=cfg,
            )
            resp_sup = input(
                f"\n[SUPERVISIÓN HUMANA — Persona Competente] ¿Autorizar '{res['accion_critica']}'? (s/n): "
            )
            final_sup = resolver_supervision(app_qaqc, cfg, aprobar=resp_sup.strip().lower() == "s")
            print("Resolución de supervisión:", final_sup["resolucion"])

    final = motor.obtener_estado(session_id)
    print("\n=== RESUMEN FINAL DE LA SIMULACIÓN ===")
    print(
        f"Puntaje: {final.puntaje_total}/100 | Integridad QA/QC: {final.integridad_qaqc}% | "
        f"Riesgo final: {final.riesgo_operativo}% | Pistas usadas: {final.pistas_usadas}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Servicio RAG y Simulador Operativo (Gate 2)")
    parser.add_argument(
        "--modo",
        choices=["simulado", "gemini"],
        default=os.getenv("MODO_EJECUCION", "simulado"),
        help="Modo de ejecución: 'simulado' (sin API) o 'gemini' (usa GEMINI_API_KEY).",
    )
    parser.add_argument(
        "--interactivo",
        action="store_true",
        help="Ejecuta el simulador operativo interactivo por consola.",
    )
    args = parser.parse_args()

    try:
        if args.interactivo:
            ejecutar_simulacion_interactiva(modo=args.modo)
        else:
            ejecutar_demo_gate2(modo=args.modo)
    except ImportError as err:
        sys.exit(
            f"Falta una dependencia ({err}). Instala con: pip install -r requirements.txt"
        )


if __name__ == "__main__":
    main()
