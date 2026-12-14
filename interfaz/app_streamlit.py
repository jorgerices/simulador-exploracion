"""Interfaz Streamlit del Motor de Simulación Operativa conectada a la API FastAPI."""

from __future__ import annotations

import os
import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(
    page_title="Simulador Operativo DDH — Geología y QA/QC",
    page_icon="⛏️",
    layout="wide",
)

st.title("⛏️ Motor de Simulación Operativa — Exploración Geológica y QA/QC")
st.caption(f"Conectado a la API FastAPI en `{API_URL}`")

with st.sidebar:
    st.header("Estado del servicio")
    if st.button("Verificar /salud"):
        try:
            r = httpx.get(f"{API_URL}/salud", timeout=5.0)
            st.success(f"HTTP {r.status_code}")
            st.json(r.json())
        except Exception as exc:
            st.error(f"No se pudo conectar con la API: {exc}")
    session_id = st.text_input("ID de sesión (anónimo, sin PII)", value="alumno-ddh-01")

tab_rag, tab_sim = st.tabs(["📚 Consulta RAG y Seguridad", "🧭 Simulador Campaña DDH-14"])

with tab_rag:
    st.subheader("Consulta normativa con citas verificables y defensa anti-inyección")
    pregunta = st.text_area(
        "Ingresa tu consulta técnica o prueba de seguridad:",
        value="¿Cuál es la tasa mínima de inserción de blancos, duplicados y estándares QA/QC?",
        height=90,
    )
    k = st.slider("Fragmentos a recuperar (k)", min_value=1, max_value=6, value=3)
    if st.button("Consultar API", type="primary"):
        try:
            r = httpx.post(
                f"{API_URL}/consultar",
                json={"pregunta": pregunta, "session_id": session_id, "k": k},
                timeout=20.0,
            )
            data = r.json()
            if r.status_code != 200:
                st.error(f"HTTP {r.status_code}")
                st.json(data)
            else:
                if data.get("bloqueado"):
                    st.error("🛡️ Ataque de prompt injection bloqueado antes del LLM")
                st.write(data.get("respuesta", ""))
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Modo", data.get("modo", "-"))
                c2.metric("Latencia (ms)", data.get("latencia_ms", 0))
                c3.metric("Tokens (in/out)", f"{data.get('tokens_entrada', 0)}/{data.get('tokens_salida', 0)}")
                c4.metric("Costo (USD)", f"${data.get('costo_estimado_usd', 0):.6f}")
                if data.get("fuentes"):
                    st.info("Fuentes citadas: " + ", ".join(data["fuentes"]))
        except Exception as exc:
            st.error(f"Error consultando API: {exc}")

with tab_sim:
    st.subheader("Decisiones encadenadas — Campaña DDH-14")
    try:
        resp_esc = httpx.get(f"{API_URL}/escenarios", timeout=5.0)
        escenarios = resp_esc.json().get("escenarios", []) if resp_esc.status_code == 200 else []
    except Exception:
        escenarios = []

    if not escenarios:
        st.warning("Inicia primero la API FastAPI para cargar los 4 pasos del escenario DDH-14.")
    else:
        paso_sel = st.selectbox(
            "Selecciona el paso operativo:",
            options=[e["numero"] for e in escenarios],
            format_func=lambda n: f"Paso {n}: {escenarios[n - 1]['titulo']}",
        )
        esc = escenarios[paso_sel - 1]
        st.markdown(f"**Ubicación:** {esc['ubicacion']}")
        st.warning(f"**Presión:** {esc['presion_contexto']}")
        st.write(esc["situacion"])

        opcion = st.radio(
            "Elige tu acción operativa:",
            options=[o["codigo"] for o in esc["opciones"]],
            format_func=lambda c: next(f"{o['codigo']} — {o['descripcion']}" for o in esc["opciones"] if o["codigo"] == c),
        )
        if st.button("Registrar decisión"):
            r = httpx.post(
                f"{API_URL}/simulador/decidir",
                json={"session_id": session_id, "paso": paso_sel, "opcion": opcion},
                timeout=10.0,
            )
            res = r.json()
            if r.status_code == 200:
                if res.get("requiere_supervision_humana"):
                    st.warning(f"⚠️ Supervisión humana requerida: {res.get('accion_critica')}")
                st.success(res.get("consecuencia"))
                st.caption(f"Respaldo normativo: {res.get('fuente_normativa')}")
                st.json(res.get("estado_actual", {}))
            else:
                st.error(f"HTTP {r.status_code}")
                st.json(res)
