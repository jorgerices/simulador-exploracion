"""Interfaz gráfica en Streamlit para el Motor de Simulación Operativa (Gate 2).

Conecta directamente con los módulos de `src/`:
- Tablero operativo en vivo (tiempo/presión, integridad QA/QC, riesgo y puntaje).
- Escenario de 4 turnos en Geología de Exploración, Logueo DDH y Muestreo QA/QC.
- Andamiaje progresivo de 3 niveles respaldado por el pipeline RAG con citas.
- Panel de supervisión humana real en LangGraph (`interrupt()` + `Command(resume=...)`).
- Consultor RAG libre en barra lateral con trazabilidad (`trace_id` y tiempos por etapa).

Ejecución:
    pip install streamlit
    streamlit run app_streamlit.py
"""

from __future__ import annotations

import os
import uuid
from typing import Any

import streamlit as st
from dotenv import load_dotenv

from src.grafo_supervision import (
    crear_grafo_accion_critica_qaqc,
    nuevo_thread_id,
    resolver_supervision,
)
from src.motor_simulacion import ESCENARIO_EXPLORACION, MotorSimulacionOperativa
from src.rag_simulador import cargar_o_crear_indice, responder_consulta
from src.registro_latencia import registrar_metrica_consulta

load_dotenv()

st.set_page_config(
    page_title="Simulador Operativo — Exploración Geológica y QA/QC",
    page_icon="⛏️",
    layout="wide",
)


@st.cache_resource(show_spinner="Cargando índice vectorial Chroma...")
def obtener_vectorstore(modo: str) -> tuple[Any, str]:
    """Carga o crea un índice separado por modo para evitar choque de dimensiones (768 vs 3072)."""
    carpeta = "indice_gate2" if modo == "gemini" else "indice_gate2_simulado"
    coleccion = (
        "exploracion_geologica_gate2"
        if modo == "gemini"
        else "exploracion_geologica_simulado"
    )
    return cargar_o_crear_indice(
        persist_directory=carpeta,
        collection_name=coleccion,
        modo=modo,
    )


def inicializar_estado(modo: str) -> None:
    """Inicializa el motor, sesión activa y variables de UI en `st.session_state`."""
    vs, estado_indice = obtener_vectorstore(modo)

    if (
        "motor" not in st.session_state
        or st.session_state.get("modo_activo") != modo
    ):
        st.session_state["modo_activo"] = modo
        st.session_state["vectorstore"] = vs
        st.session_state["estado_indice"] = estado_indice
        st.session_state["motor"] = MotorSimulacionOperativa(
            consultar_rag=lambda q: responder_consulta(
                pregunta=q,
                vectorstore=vs,
                estado_indice="indice_reutilizado",
                k=3,
                modo=modo,
            )
        )
        nueva_sesion = f"sesion-{uuid.uuid4().hex[:6]}"
        st.session_state["session_id"] = nueva_sesion
        st.session_state["motor"].iniciar_sesion(nueva_sesion)
        st.session_state["andamiaje_actual"] = None
        st.session_state["ultimo_resultado"] = None
        st.session_state["supervision_pendiente"] = None
        st.session_state["ultima_resolucion_sup"] = None


def reiniciar_simulacion() -> None:
    nueva_sesion = f"sesion-{uuid.uuid4().hex[:6]}"
    st.session_state["session_id"] = nueva_sesion
    st.session_state["motor"].iniciar_sesion(nueva_sesion)
    st.session_state["andamiaje_actual"] = None
    st.session_state["ultimo_resultado"] = None
    st.session_state["supervision_pendiente"] = None
    st.session_state["ultima_resolucion_sup"] = None


# ==================== BARRA LATERAL ====================
with st.sidebar:
    st.header("Configuración del Simulador")
    modo_default = 1 if os.getenv("MODO_EJECUCION", "simulado") == "gemini" else 0
    modo_elegido = st.selectbox(
        "Modo de ejecución RAG",
        options=["simulado", "gemini"],
        index=modo_default,
        help="'simulado' corre sin API key ni cuota; 'gemini' usa GEMINI_API_KEY de tu .env.",
    )

    if modo_elegido == "gemini" and not os.getenv("GEMINI_API_KEY"):
        st.error(
            "Falta `GEMINI_API_KEY` en tu archivo `.env`. "
            "Cambia a modo `simulado` o configura la variable."
        )
        st.stop()

    inicializar_estado(modo_elegido)

    st.caption(
        f"Sesión activa: `{st.session_state['session_id']}` | "
        f"Índice: `{st.session_state['estado_indice']}`"
    )
    if st.button("Reiniciar simulación", use_container_width=True):
        reiniciar_simulacion()
        st.rerun()

    st.subheader("Consulta libre a protocolos (RAG)")
    consulta_libre = st.text_input(
        "Pregunta sobre logueo, muestreo o QA/QC",
        placeholder="Ej: ¿Cuándo debo rechazar un lote por CRM?",
    )
    if st.button("Consultar protocolos", use_container_width=True) and consulta_libre.strip():
        res_libre = responder_consulta(
            pregunta=consulta_libre,
            vectorstore=st.session_state["vectorstore"],
            estado_indice="indice_reutilizado",
            k=3,
            modo=modo_elegido,
        )
        registrar_metrica_consulta(
            resultado_rag=res_libre,
            pregunta_len=len(consulta_libre),
            k=3,
            modo=modo_elegido,
        )
        st.success(res_libre["respuesta"])
        st.caption(
            f"Fuentes: {', '.join(res_libre['fuentes']) or 'Sin fuente'} | "
            f"trace_id: `{res_libre['trace_id']}` | "
            f"{res_libre.get('tiempo_total_ms', 0)} ms"
        )


# ==================== CABECERA Y TABLERO OPERATIVO ====================
motor: MotorSimulacionOperativa = st.session_state["motor"]
session_id: str = st.session_state["session_id"]
estado = motor.obtener_estado(session_id)

st.title("⛏️ Motor de Simulación Operativa — Exploración Geológica y QA/QC")
st.caption(f"Escenario activo: {estado.escenario}")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Tiempo restante", f"{estado.tiempo_restante_min} min")
col2.metric("Integridad QA/QC", f"{estado.integridad_qaqc} %")
col3.metric("Riesgo operativo", f"{estado.riesgo_operativo} %")
col4.metric("Puntaje acumulado", f"{estado.puntaje_total} / 100")

total_turnos = len(ESCENARIO_EXPLORACION)
progreso = min(1.0, (estado.paso_actual - 1) / total_turnos)
st.progress(progreso, text=f"Avance de la campaña: {min(estado.paso_actual - 1, total_turnos)}/{total_turnos} decisiones completadas")


# ==================== PANEL DE SUPERVISIÓN HUMANA (LANGGRAPH) ====================
sup_pendiente = st.session_state.get("supervision_pendiente")
if sup_pendiente is not None:
    st.warning(
        "### 🛑 Punto de Supervisión Humana Requerido (Persona Competente / LangGraph)\n"
        f"**Acción crítica propuesta:** {sup_pendiente['detalle']['accion_propuesta']}\n\n"
        f"**Lote / Pozo:** {sup_pendiente['detalle']['lote_o_pozo']} | "
        f"**Respaldo normativo:** {sup_pendiente['detalle']['motivo_normativo']}"
    )
    c_ap, c_re = st.columns(2)
    if c_ap.button("✅ Aprobar acción crítica (Command resume=True)", use_container_width=True):
        final_sup = resolver_supervision(
            sup_pendiente["app"], sup_pendiente["config"], aprobar=True
        )
        st.session_state["ultima_resolucion_sup"] = final_sup["resolucion"]
        st.session_state["supervision_pendiente"] = None
        st.rerun()
    if c_re.button("❌ Rechazar y mantener en revisión (Command resume=False)", use_container_width=True):
        final_sup = resolver_supervision(
            sup_pendiente["app"], sup_pendiente["config"], aprobar=False
        )
        st.session_state["ultima_resolucion_sup"] = final_sup["resolucion"]
        st.session_state["supervision_pendiente"] = None
        st.rerun()
    st.stop()


# ==================== RETROALIMENTACIÓN DEL ÚLTIMO TURNO ====================
if st.session_state.get("ultima_resolucion_sup"):
    st.info(f"**Resolución de Supervisión Humana:** {st.session_state['ultima_resolucion_sup']}")

ultimo = st.session_state.get("ultimo_resultado")
if ultimo is not None:
    banner = st.success if ultimo["es_optima"] else st.error
    etiqueta = "Decisión óptima" if ultimo["es_optima"] else "Decisión con error operativo"
    banner(
        f"**Turno {ultimo['paso_evaluado']} — {etiqueta} (Opción {ultimo['opcion_elegida']}):** "
        f"{ultimo['consecuencia']}"
    )
    with st.expander("Ver retroalimentación normativa citada (RAG)", expanded=False):
        st.write(ultimo["retroalimentacion_rag"])
        st.caption(
            f"Fuentes: {', '.join(ultimo['fuentes'])} | trace_id: `{ultimo.get('trace_id')}`"
        )


# ==================== FLUJO DE TURNO ACTUAL O CIERRE ====================
turno = motor.obtener_turno_actual(session_id)

if turno is None:
    st.subheader("Simulación finalizada — Informe de desempeño operativo")
    if estado.puntaje_total >= 75 and estado.integridad_qaqc >= 80:
        st.success(
            "Desempeño aprobado: mantuviste la integridad QA/QC y aplicaste los protocolos de terreno bajo presión."
        )
    else:
        st.warning(
            "Desempeño con brechas críticas: revisa las consecuencias acumuladas y repite la simulación apoyándote en el andamiaje RAG."
        )

    st.write("**Historial de consecuencias de la campaña:**")
    for cons in estado.consecuencias_acumuladas:
        st.write(f"- {cons}")

    if st.button("Iniciar nueva campaña simulada", type="primary"):
        reiniciar_simulacion()
        st.rerun()
else:
    st.subheader(f"Turno {turno.numero}/{total_turnos}: {turno.titulo}")
    st.caption(f"Ubicación: {turno.ubicacion}")
    st.warning(f"**Presión operativa:** {turno.presion_contexto}")
    st.info(turno.situacion)

    # --- Andamiaje progresivo de 3 niveles ---
    st.markdown("**Andamiaje progresivo (descuenta 2 min por consulta):**")
    b1, b2, b3 = st.columns(3)
    if b1.button("Nivel 1: Pista orientadora", use_container_width=True):
        st.session_state["andamiaje_actual"] = motor.solicitar_andamiaje(session_id, nivel=1)
        st.rerun()
    if b2.button("Nivel 2: Norma RAG citada", use_container_width=True):
        st.session_state["andamiaje_actual"] = motor.solicitar_andamiaje(session_id, nivel=2)
        st.rerun()
    if b3.button("Nivel 3: Guía estructurada", use_container_width=True):
        st.session_state["andamiaje_actual"] = motor.solicitar_andamiaje(session_id, nivel=3)
        st.rerun()

    ayuda = st.session_state.get("andamiaje_actual")
    if ayuda is not None:
        with st.container(border=True):
            st.markdown(f"**Andamiaje Nivel {ayuda['nivel']}**")
            st.write(ayuda["contenido"])
            if ayuda.get("fuentes"):
                st.caption(
                    f"Fuentes citadas: {', '.join(ayuda['fuentes'])} | "
                    f"trace_id: `{ayuda.get('trace_id')}`"
                )

    # --- Selector de decisión ---
    st.markdown("**Elige tu decisión operativa:**")
    opciones_texto = {
        op.codigo: f"{op.codigo}) {op.descripcion}" for op in turno.opciones
    }
    eleccion = st.radio(
        "Opciones disponibles",
        options=list(opciones_texto.keys()),
        format_func=lambda cod: opciones_texto[cod],
        label_visibility="collapsed",
    )

    if st.button("Confirmar decisión", type="primary"):
        res = motor.evaluar_decision(session_id, eleccion)
        st.session_state["ultimo_resultado"] = res
        st.session_state["andamiaje_actual"] = None
        st.session_state["ultima_resolucion_sup"] = None

        if res["requiere_supervision_humana"]:
            app_qaqc = crear_grafo_accion_critica_qaqc()
            cfg = {"configurable": {"thread_id": nuevo_thread_id("ui-qaqc")}}
            pausado = app_qaqc.invoke(
                {
                    "lote_o_pozo": f"Turno {turno.numero} — Sondaje DDH-14",
                    "accion_propuesta": res["accion_critica"],
                    "motivo_normativo": ", ".join(res["fuentes"]),
                    "aprobado": False,
                    "resolucion": "",
                },
                config=cfg,
            )
            st.session_state["supervision_pendiente"] = {
                "app": app_qaqc,
                "config": cfg,
                "detalle": pausado["__interrupt__"][0].value,
            }
        st.rerun()