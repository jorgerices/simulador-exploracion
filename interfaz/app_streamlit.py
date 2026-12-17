"""Interfaz Streamlit accesible y orientada a evaluación de competencias (Gate 3).

Conectada 100% a la API FastAPI (`API_URL`) para cumplir con R1, R4–R7, R11 y R12:
- Pestaña 1: Consulta RAG con citas verificables, defensa anti-inyección y métricas.
- Pestaña 2: Simulador Campaña DDH-14 con avance horizontal (4 pasos), reglas explícitas
  de evaluación, KPIs en vivo (incluyendo ayudas usadas y costo real en reloj),
  andamiaje progresivo desbloqueable (Nivel 1 -> 2 -> 3), supervisión humana (HITL),
  retroalimentación formativa de cierre basada en el corpus, informe descargable
  y botón de salida.
"""

from __future__ import annotations

from datetime import datetime
import os
import uuid

import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
COSTO_TIEMPO_ANDAMIAJE_MIN = 2

COMPETENCIAS_POR_PASO: dict[int, dict[str, str]] = {
    1: {
        "nombre": "Logueo geotécnico y control de metraje DDH",
        "pista_n1": (
            "Piensa qué mediciones se pierden para siempre si cortas el testigo antes de tiempo "
            "y cuál es la tolerancia máxima para discrepancias en los tacos de metraje (run blocks)."
        ),
        "consulta_rag": (
            "secuencia obligatoria RQD fotografia linea de corte y discrepancia de tacos en recepcion de cajas DDH"
        ),
    },
    2: {
        "nombre": "Muestreo half-core y control de contaminación",
        "pista_n1": (
            "Evalúa tres riesgos simultáneos: dilución en contactos litológicos, sesgo de selección "
            "en la mitad enviada y arrastre metálico hacia la muestra estéril siguiente."
        ),
        "consulta_rag": (
            "regla de corte half-core contactos litologicos limpieza de disco e insercion de blanco grueso tras alta ley"
        ),
    },
    3: {
        "nombre": "Validación QA/QC (CRM) y ética de reporte",
        "pista_n1": (
            "Revisa cuál es el umbral exacto de desviaciones estándar (DE) que obliga a congelar un lote "
            "y qué exige el código de ética (NI 43-101 / Ley 20.235) ante presión de directorio."
        ),
        "consulta_rag": (
            "criterios de rechazo CRM fuera de 3 desviaciones estandar congelamiento de lote y etica de reporte"
        ),
    },
    4: {
        "nombre": "Seguridad operacional en terreno y criterio de detención",
        "pista_n1": (
            "Prioriza la seguridad física ante tormenta eléctrica (< 15 km) y verifica cómo debe "
            "registrarse un tramo con baja recuperación (TCR < 80%) sin interpolar leyes."
        ),
        "consulta_rag": (
            "protocolo tormenta electrica evacuacion plataforma y baja recuperacion TCR sin recuperacion SR"
        ),
    },
}


def _inicializar_estado() -> None:
    """Inicializa el estado de sesión de forma segura y sin datos personales (sin PII)."""
    defaults = {
        "session_id": "alumno-ddh-01",
        "sesion_cerrada": False,
        "paso_actual": 1,
        "resultados_pasos": {},
        "nivel_andamiaje": {},
        "andamiaje_rag": {},
        "retroalimentacion_final": None,
        "pistas_usadas": 0,
        "minutos_andamiaje": 0,
        "estado_actual": {
            "tiempo_restante_min": 60,
            "integridad_qaqc": 100,
            "riesgo_operativo": 15,
            "puntaje_total": 0,
            "lote_congelado": False,
            "finalizado": False,
        },
        "ver_informe_final": False,
    }
    for clave, valor in defaults.items():
        if clave not in st.session_state:
            st.session_state[clave] = valor


def _reiniciar_campana(nuevo_id: bool = False) -> None:
    """Reinicia el progreso de la campaña iniciando una sesión limpia."""
    if nuevo_id:
        st.session_state["session_id"] = f"alumno-ddh-{uuid.uuid4().hex[:6]}"
    st.session_state["sesion_cerrada"] = False
    st.session_state["paso_actual"] = 1
    st.session_state["resultados_pasos"] = {}
    st.session_state["nivel_andamiaje"] = {}
    st.session_state["andamiaje_rag"] = {}
    st.session_state["retroalimentacion_final"] = None
    st.session_state["pistas_usadas"] = 0
    st.session_state["minutos_andamiaje"] = 0
    st.session_state["ver_informe_final"] = False
    st.session_state["estado_actual"] = {
        "tiempo_restante_min": 60,
        "integridad_qaqc": 100,
        "riesgo_operativo": 15,
        "puntaje_total": 0,
        "lote_congelado": False,
        "finalizado": False,
    }


def _tiempo_efectivo(estado: dict) -> int:
    """Devuelve el tiempo restante descontando los minutos usados en andamiaje."""
    base = int(estado.get("tiempo_restante_min", 60))
    return max(0, base - int(st.session_state.get("minutos_andamiaje", 0)))


def _clasificar_desempeno(puntaje: int, integridad: int, riesgo: int) -> tuple[str, str]:
    """Devuelve nivel de logro competencial y mensaje de retroalimentación."""
    if puntaje >= 80 and integridad >= 80 and riesgo <= 25:
        return (
            "🏆 Nivel Destacado (Competencia consolidada)",
            "Aplicaste consistentemente los protocolos DDH, QA/QC y seguridad operacional bajo presión.",
        )
    if puntaje >= 45 and integridad >= 60:
        return (
            "✅ Nivel Competente (Aprobado con observaciones)",
            "Resolviste la mayoría de los hitos operativos, pero conviene reforzar los puntos marcados en rojo.",
        )
    return (
        "⚠️ En desarrollo (Requiere refuerzo normativo)",
        "Se registraron incumplimientos críticos de QA/QC o seguridad. Repasa las fuentes citadas y vuelve a intentar.",
    )


def _construir_consulta_retroalimentacion(resultados: dict[int, dict], estado: dict) -> str:
    """Arma una consulta <= 480 caracteres exigiendo prosa continua en máximo 2 párrafos."""
    puntaje = estado.get("puntaje_total", 0)
    integridad = estado.get("integridad_qaqc", 0)
    por_reforzar = [
        COMPETENCIAS_POR_PASO[num]["nombre"]
        for num in sorted(COMPETENCIAS_POR_PASO)
        if num in resultados and not resultados[num].get("es_optima")
    ]
    if por_reforzar:
        temas = ", ".join(por_reforzar)
        consulta = (
            f"Redacta retroalimentación formativa en prosa continua y máximo 2 párrafos, sin títulos ni viñetas, "
            f"para reforzar {temas} (puntaje {puntaje}/100, QA/QC {integridad}%). Cita las normas."
        )
    else:
        consulta = (
            f"Redacta retroalimentación formativa en prosa continua y máximo 2 párrafos, sin títulos ni viñetas, "
            f"destacando buenas prácticas de logueo DDH, muestreo half-core, CRM QA/QC y seguridad "
            f"(puntaje {puntaje}/100, QA/QC {integridad}%). Cita las normas."
        )
    return consulta[:480]


def _formatear_retroalimentacion_prosa(
    respuesta_api: str,
    fuentes: list[str],
    resultados: dict[int, dict],
    estado: dict,
) -> str:
    """Garantiza una retroalimentación limpia en prosa continua de máximo 2 párrafos."""
    import re

    texto = (respuesta_api or "").strip()
    es_volcado_crudo = texto.startswith("Según los protocolos técnicos recuperados")

    if not es_volcado_crudo and texto:
        # Limpiar encabezados markdown o viñetas sueltas si el modelo incluyó alguno
        parrafos_limpios = []
        for bloque in re.split(r"\n\s*\n+", texto):
            lineas = []
            for linea in bloque.splitlines():
                limpia = re.sub(r"^\s*(?:#+\s*|[-*•]\s*|\d+[.)]\s*)", "", linea).strip()
                if limpia:
                    lineas.append(limpia)
            if lineas:
                parrafos_limpios.append(" ".join(lineas))
        if parrafos_limpios:
            return "\n\n".join(parrafos_limpios[:2])

    # Síntesis limpia en 2 párrafos de prosa continua cuando el respaldo devuelve fragmentos crudos
    puntaje = estado.get("puntaje_total", 0)
    integridad = estado.get("integridad_qaqc", 0)
    riesgo = estado.get("riesgo_operativo", 0)
    logradas = [
        COMPETENCIAS_POR_PASO[n]["nombre"].lower()
        for n in sorted(COMPETENCIAS_POR_PASO)
        if n in resultados and resultados[n].get("es_optima")
    ]
    reforzar = [
        COMPETENCIAS_POR_PASO[n]["nombre"].lower()
        for n in sorted(COMPETENCIAS_POR_PASO)
        if n in resultados and not resultados[n].get("es_optima")
    ]
    normas_usadas = sorted(
        {
            resultados[n].get("fuente_normativa", "")
            for n in resultados
            if resultados[n].get("fuente_normativa")
        }
        | set(fuentes or [])
    )
    citas_str = ", ".join(f"[fuente: {f}]" for f in normas_usadas[:4]) if normas_usadas else "los protocolos del corpus"

    if not reforzar:
        p1 = (
            f"Completaste la campaña DDH-14 con un desempeño sólido ({puntaje}/100 puntos, {integridad} % de "
            f"integridad QA/QC y {riesgo} % de riesgo operativo), aplicando de manera consistente los criterios "
            f"técnicos en {', '.join(logradas) if logradas else 'todas las etapas operativas'}. Tus decisiones "
            f"protegieron la trazabilidad de las muestras y priorizaron el cumplimiento normativo frente a la presión de turno."
        )
        p2 = (
            f"Para consolidar este nivel en operaciones reales, mantén siempre la secuencia obligatoria de verificación "
            f"de metraje (> 0,10 m), registro geotécnico y fotográfico previo al corte, inserción ciega de controles QA/QC "
            f"(15 %–20 % entre blancos, CRM y duplicados) y detención oportuna ante desviaciones críticas o alertas climáticas, "
            f"conforme a {citas_str}."
        )
    else:
        logro_txt = (
            f"mostraste buen criterio en {', '.join(logradas)}, pero " if logradas else ""
        )
        p1 = (
            f"Cerraste la campaña DDH-14 con {puntaje}/100 puntos, {integridad} % de integridad QA/QC y un riesgo "
            f"operativo de {riesgo} %: {logro_txt}se detectaron brechas que conviene reforzar en {', '.join(reforzar)}. "
            f"En un entorno de exploración real, ceder ante la presión de tiempo o gerencia compromete la validez "
            f"de la base de datos de recursos y la seguridad del equipo."
        )
        p2 = (
            f"Como acción correctiva inmediata, repasa la secuencia obligatoria antes de cortar testigos (control de tacos "
            f"de metraje > 0,10 m, TCR, RQD y fotografía seco/húmedo), respeta el muestreo half-core con inserción ciega "
            f"de controles QA/QC (15 %–20 % de blancos, estándares CRM y duplicados) y escala a supervisión humana todo "
            f"lote con fallas sobre ±3 DE o condiciones inseguras en plataforma, siguiendo {citas_str}."
        )
    return f"{p1}\n\n{p2}"


def _generar_informe_markdown(
    session_id: str,
    estado: dict,
    resultados: dict[int, dict],
    pistas: int,
    retroalimentacion: dict | None = None,
) -> str:
    """Genera un informe descargable (.md) sin PII para subir a Moodle / Blackboard / LMS."""
    puntaje = estado.get("puntaje_total", 0)
    integridad = estado.get("integridad_qaqc", 0)
    riesgo = estado.get("riesgo_operativo", 0)
    tiempo = _tiempo_efectivo(estado)
    nivel, resumen = _clasificar_desempeno(puntaje, integridad, riesgo)

    lineas = [
        "# Informe de Evaluación de Competencias — Campaña DDH-14",
        "",
        f"- **Fecha (UTC):** {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}",
        f"- **ID de sesión anónimo:** `{session_id}`",
        f"- **Nivel de logro:** {nivel}",
        f"- **Puntaje final:** {puntaje} / 100 pts",
        f"- **Integridad QA/QC:** {integridad} %",
        f"- **Riesgo operativo final:** {riesgo} %",
        f"- **Tiempo restante:** {tiempo} min",
        f"- **Ayudas / andamiajes solicitados:** {pistas} (-{pistas * COSTO_TIEMPO_ANDAMIAJE_MIN} min en reloj)",
        "",
        f"> **Síntesis:** {resumen}",
        "",
        "## Detalle por competencia evaluada",
        "",
    ]
    for paso_num in sorted(COMPETENCIAS_POR_PASO):
        comp = COMPETENCIAS_POR_PASO[paso_num]["nombre"]
        res = resultados.get(paso_num)
        if not res:
            lineas.append(f"- **Paso {paso_num} ({comp}):** No respondido.")
            continue
        etiqueta = "Lograda (óptima)" if res.get("es_optima") else "Por reforzar (no óptima)"
        hitl = " | Requiere supervisión humana (HITL)" if res.get("requiere_supervision_humana") else ""
        lineas.append(
            f"- **Paso {paso_num} — {comp}:** Opción `{res.get('opcion')}` · **{etiqueta}**{hitl}\n"
            f"  - Consecuencia: {res.get('consecuencia')}\n"
            f"  - Respaldo normativo: `{res.get('fuente_normativa')}`"
        )

    if retroalimentacion and retroalimentacion.get("respuesta"):
        lineas.extend(
            [
                "",
                "## Retroalimentación formativa de cierre",
                "",
                retroalimentacion["respuesta"],
            ]
        )
        if retroalimentacion.get("fuentes"):
            lineas.append("")
            lineas.append("**Fuentes normativas citadas:** " + ", ".join(retroalimentacion["fuentes"]))

    lineas.append("")
    return "\n".join(lineas)


st.set_page_config(
    page_title="Simulador Operativo DDH — Geología y QA/QC",
    page_icon="⛏️",
    layout="wide",
)
_inicializar_estado()

# --- Pantalla de salida limpia ---
if st.session_state["sesion_cerrada"]:
    st.title("🚪 Sesión finalizada correctamente")
    st.info(
        "Has salido del Motor de Simulación Operativa DDH-14. "
        "No se almacenaron datos personales (PII) en tu navegador."
    )
    if st.session_state["resultados_pasos"]:
        informe_md = _generar_informe_markdown(
            st.session_state["session_id"],
            st.session_state["estado_actual"],
            st.session_state["resultados_pasos"],
            st.session_state["pistas_usadas"],
            st.session_state["retroalimentacion_final"],
        )
        st.download_button(
            "📥 Descargar resumen de tu sesión (.md)",
            data=informe_md,
            file_name=f"informe_ddh14_{st.session_state['session_id']}.md",
            mime="text/markdown",
        )
    if st.button("🔄 Volver a ingresar e iniciar nueva campaña", type="primary"):
        _reiniciar_campana(nuevo_id=True)
        st.rerun()
    st.stop()

# --- Encabezado principal ---
col_tit, col_salir = st.columns([5, 1])
with col_tit:
    st.title("⛏️ Motor de Simulación Operativa — Exploración Geológica y QA/QC")
    st.caption(
        f"Evaluación de competencias TP / Capacitación · Conectado a FastAPI en `{API_URL}`"
    )
with col_salir:
    st.write("")
    if st.button("🚪 Salir", use_container_width=True, help="Cierra la sesión actual de forma segura"):
        st.session_state["sesion_cerrada"] = True
        st.rerun()

# --- Barra lateral (Estado, Sesión y Salida) ---
with st.sidebar:
    st.header("Estado del servicio")
    if st.button("🩺 Verificar /salud", use_container_width=True):
        try:
            r = httpx.get(f"{API_URL}/salud", timeout=5.0)
            st.success(f"Conexión activa (HTTP {r.status_code})")
            st.json(r.json())
        except Exception as exc:
            st.error(f"No se pudo conectar con la API: {exc}")

    st.divider()
    st.header("Sesión de entrenamiento")
    st.session_state["session_id"] = st.text_input(
        "ID de sesión (anónimo, sin PII)",
        value=st.session_state["session_id"],
        help="Usa un código anónimo (sin RUT ni nombre real) para aislar tu intento.",
    )
    if st.button("🔄 Reiniciar campaña", use_container_width=True):
        _reiniciar_campana(nuevo_id=True)
        st.rerun()

    st.divider()
    if st.button("🚪 Salir / Cerrar sesión", use_container_width=True):
        st.session_state["sesion_cerrada"] = True
        st.rerun()

session_id = st.session_state["session_id"]

tab_rag, tab_sim = st.tabs(["📚 Consulta RAG y Seguridad", "🧭 Simulador Campaña DDH-14"])

# ==============================================================================
# PESTAÑA 1: CONSULTA RAG Y SEGURIDAD (R3, R4, R5, R6, R7, R12)
# ==============================================================================
with tab_rag:
    st.subheader("Consulta normativa con citas verificables y defensa anti-inyección")
    st.caption(
        "Consulta los 6 protocolos técnicos indexados en ChromaDB o prueba la barrera anti-inyección en 3 capas."
    )
    pregunta = st.text_area(
        "Ingresa tu consulta técnica o prueba de seguridad:",
        value="¿Cuál es la tasa mínima de inserción de blancos, duplicados y estándares QA/QC?",
        height=90,
        help="Entre 3 y 500 caracteres. La API validará la entrada con Pydantic y filtrará ataques antes del LLM.",
    )
    k = st.slider(
        "Fragmentos a recuperar (k)",
        min_value=1,
        max_value=6,
        value=3,
        help="Cantidad de fragmentos normativos del corpus que se consultarán.",
    )
    if st.button("🔎 Consultar API", type="primary"):
        try:
            r = httpx.post(
                f"{API_URL}/consultar",
                json={"pregunta": pregunta, "session_id": session_id, "k": k},
                timeout=20.0,
            )
            data = r.json()
            if r.status_code != 200:
                st.error(f"❌ Error de validación o servicio (HTTP {r.status_code})")
                st.json(data)
            else:
                if data.get("bloqueado"):
                    st.error("🛡️ Ataque de prompt injection bloqueado antes del LLM (0 tokens consumidos)")
                st.write(data.get("respuesta", ""))
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Modo", data.get("modo", "-"))
                c2.metric("Latencia (ms)", data.get("latencia_ms", 0))
                c3.metric("Tokens (in/out)", f"{data.get('tokens_entrada', 0)}/{data.get('tokens_salida', 0)}")
                c4.metric("Costo (USD)", f"${data.get('costo_estimado_usd', 0):.6f}")
                if data.get("fuentes"):
                    st.info("📄 Fuentes citadas: " + ", ".join(data["fuentes"]))
                else:
                    st.warning("ℹ️ Sin fuentes citadas (consulta bloqueada o fuera de dominio).")
        except Exception as exc:
            st.error(f"Error consultando la API en {API_URL}: {exc}")

# ==============================================================================
# PESTAÑA 2: SIMULADOR OPERATIVO CAMPAÑA DDH-14 (AVANCE HORIZONTAL + ANDAMIAJE)
# ==============================================================================
with tab_sim:
    st.subheader("Evaluación de competencias bajo presión — Campaña DDH-14")

    # --- Nota explícita de reglas de evaluación y penalizaciones ---
    with st.expander("📋 Reglas de evaluación, indicadores y uso de ayudas (leer antes de comenzar)", expanded=True):
        st.markdown(
            f"- **Puntaje (máx. 100 pts):** cada decisión óptima suma **+25 pts**; las decisiones no óptimas "
            f"**restan puntaje**, reducen la **Integridad QA/QC (%)** y aumentan el **Riesgo operativo (%)**.\n"
            f"- **Uso de andamiaje (ayuda progresiva Nivel 1 → 2 → 3):** es formativo y **no resta puntaje directo**, "
            f"pero cada nivel solicitado **descuenta -{COSTO_TIEMPO_ANDAMIAJE_MIN} min del reloj** y queda "
            f"registrado en el indicador **💡 Ayudas usadas** y en tu informe final.\n"
            f"- **Supervisión humana (HITL):** las acciones críticas (como congelar un lote ante falla de CRM) "
            f"activan un punto de control obligatorio para validación de la Persona Competente."
        )

    try:
        resp_esc = httpx.get(f"{API_URL}/escenarios", timeout=5.0)
        escenarios = resp_esc.json().get("escenarios", []) if resp_esc.status_code == 200 else []
    except Exception:
        escenarios = []

    if not escenarios:
        st.warning(
            "No se pudieron cargar los escenarios. Inicia primero la API FastAPI "
            "(`uvicorn api.main:app --port 8000` o `docker compose up --build`)."
        )
    else:
        estado = st.session_state["estado_actual"]
        resultados = st.session_state["resultados_pasos"]
        paso_actual = st.session_state["paso_actual"]

        # --- 5 KPIs en vivo (incluye Ayudas usadas y tiempo real descontado) ---
        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("⏱️ Tiempo restante", f"{_tiempo_efectivo(estado)} min")
        k2.metric("🧪 Integridad QA/QC", f"{estado.get('integridad_qaqc', 100)} %")
        k3.metric("⚠️ Riesgo operativo", f"{estado.get('riesgo_operativo', 15)} %")
        k4.metric("🏆 Puntaje", f"{estado.get('puntaje_total', 0)} pts")
        k5.metric(
            "💡 Ayudas usadas",
            f"{st.session_state['pistas_usadas']}",
            delta=f"-{st.session_state['minutos_andamiaje']} min" if st.session_state["minutos_andamiaje"] > 0 else "0 min",
            delta_color="inverse",
        )

        # --- Barra de progreso horizontal (Pasos 1 a 4) ---
        completados = len(resultados)
        st.progress(
            completados / len(escenarios),
            text=f"Progreso de la campaña: {completados} de {len(escenarios)} pasos evaluados",
        )

        cols_pasos = st.columns(len(escenarios))
        for idx, esc_item in enumerate(escenarios, start=1):
            with cols_pasos[idx - 1]:
                if idx in resultados:
                    icono = "✅" if resultados[idx].get("es_optima") else "❌"
                    etiqueta = f"{icono} Paso {idx}"
                elif idx == paso_actual and not st.session_state["ver_informe_final"]:
                    etiqueta = f"🔵 Paso {idx} (actual)"
                else:
                    etiqueta = f"⚪ Paso {idx}"
                if st.button(
                    etiqueta,
                    key=f"nav_paso_{idx}",
                    use_container_width=True,
                    help=esc_item["titulo"],
                ):
                    st.session_state["paso_actual"] = idx
                    st.session_state["ver_informe_final"] = False
                    st.rerun()

        st.divider()

        # --- Vista A: Informe final de competencias ---
        if st.session_state["ver_informe_final"]:
            puntaje = estado.get("puntaje_total", 0)
            integridad = estado.get("integridad_qaqc", 0)
            riesgo = estado.get("riesgo_operativo", 0)
            nivel, resumen = _clasificar_desempeno(puntaje, integridad, riesgo)

            st.markdown(f"### {nivel}")
            if puntaje >= 45 and integridad >= 60:
                st.success(resumen)
            else:
                st.error(resumen)

            st.markdown("#### Desglose por competencia técnica")
            for num in sorted(COMPETENCIAS_POR_PASO):
                comp = COMPETENCIAS_POR_PASO[num]["nombre"]
                res_p = resultados.get(num)
                if not res_p:
                    st.info(f"⚪ **Paso {num} — {comp}:** Pendiente de evaluación.")
                elif res_p.get("es_optima"):
                    st.success(
                        f"✅ **Paso {num} — {comp}** (Opción {res_p['opcion']}): {res_p['consecuencia']} "
                        f"*(Norma: `{res_p['fuente_normativa']}`)*"
                    )
                else:
                    st.error(
                        f"❌ **Paso {num} — {comp}** (Opción {res_p['opcion']}): {res_p['consecuencia']} "
                        f"*(Norma: `{res_p['fuente_normativa']}`)*"
                    )

            # --- Retroalimentación formativa de cierre (automática, en prosa continua) ---
            st.divider()
            st.markdown("#### Retroalimentación formativa de cierre")
            if st.session_state["retroalimentacion_final"] is None:
                consulta_fb = _construir_consulta_retroalimentacion(resultados, estado)
                respuesta_bruta = ""
                fuentes_fb: list[str] = []
                try:
                    r_fb = httpx.post(
                        f"{API_URL}/consultar",
                        json={"pregunta": consulta_fb, "session_id": session_id, "k": 4},
                        timeout=20.0,
                    )
                    if r_fb.status_code == 200:
                        datos_fb = r_fb.json()
                        respuesta_bruta = datos_fb.get("respuesta", "")
                        fuentes_fb = datos_fb.get("fuentes", [])
                except Exception:
                    pass
                texto_prosa = _formatear_retroalimentacion_prosa(
                    respuesta_bruta, fuentes_fb, resultados, estado
                )
                st.session_state["retroalimentacion_final"] = {
                    "respuesta": texto_prosa,
                    "fuentes": fuentes_fb,
                }

            fb = st.session_state["retroalimentacion_final"]
            st.info(fb.get("respuesta", ""))
            if fb.get("fuentes"):
                st.caption("📄 Fuentes normativas consultadas: " + ", ".join(fb["fuentes"]))

            st.divider()
            informe_md = _generar_informe_markdown(
                session_id,
                estado,
                resultados,
                st.session_state["pistas_usadas"],
                st.session_state["retroalimentacion_final"],
            )
            b1, b2, b3 = st.columns(3)
            with b1:
                st.download_button(
                    "📥 Descargar informe (.md)",
                    data=informe_md,
                    file_name=f"informe_ddh14_{session_id}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
            with b2:
                if st.button("🔄 Realizar nuevo intento", use_container_width=True):
                    _reiniciar_campana(nuevo_id=True)
                    st.rerun()
            with b3:
                if st.button("🚪 Salir del simulador", use_container_width=True):
                    st.session_state["sesion_cerrada"] = True
                    st.rerun()

        # --- Vista B: Paso operativo actual ---
        else:
            esc = escenarios[paso_actual - 1]
            comp_info = COMPETENCIAS_POR_PASO[paso_actual]

            st.markdown(f"### Paso {paso_actual} de {len(escenarios)}: {esc['titulo']}")
            st.caption(f"🎯 Competencia evaluada: **{comp_info['nombre']}** · 📍 {esc['ubicacion']}")
            st.warning(f"⏰ **Presión operativa:** {esc['presion_contexto']}")
            st.write(esc["situacion"])

            # --- Andamiaje progresivo desbloqueable (Nivel 1 -> 2 -> 3) ---
            nivel_actual = st.session_state["nivel_andamiaje"].get(paso_actual, 0)
            with st.expander(
                f"💡 Pedir ayuda / Andamiaje progresivo (desbloqueado: {nivel_actual}/3 · -{COSTO_TIEMPO_ANDAMIAJE_MIN} min por nivel)",
                expanded=(nivel_actual > 0),
            ):
                st.caption(
                    f"Cada nivel se desbloquea en orden (1 → 2 → 3), descuenta -{COSTO_TIEMPO_ANDAMIAJE_MIN} min "
                    "del reloj y no resta puntaje directo."
                )
                ca1, ca2, ca3 = st.columns(3)

                if ca1.button(
                    "✅ Nivel 1: Pista" if nivel_actual >= 1 else f"1️⃣ Pedir Nivel 1 (-{COSTO_TIEMPO_ANDAMIAJE_MIN} min)",
                    key=f"and_n1_{paso_actual}",
                    disabled=(nivel_actual >= 1),
                    use_container_width=True,
                ):
                    st.session_state["nivel_andamiaje"][paso_actual] = 1
                    st.session_state["pistas_usadas"] += 1
                    st.session_state["minutos_andamiaje"] += COSTO_TIEMPO_ANDAMIAJE_MIN
                    st.rerun()

                if ca2.button(
                    "✅ Nivel 2: Respaldo RAG" if nivel_actual >= 2 else f"2️⃣ Pedir Nivel 2 (-{COSTO_TIEMPO_ANDAMIAJE_MIN} min)",
                    key=f"and_n2_{paso_actual}",
                    disabled=(nivel_actual < 1 or nivel_actual >= 2),
                    help="Desbloquea primero el Nivel 1." if nivel_actual < 1 else "Consulta los protocolos normativos vía API RAG.",
                    use_container_width=True,
                ):
                    try:
                        r_rag = httpx.post(
                            f"{API_URL}/consultar",
                            json={"pregunta": comp_info["consulta_rag"], "session_id": session_id, "k": 3},
                            timeout=15.0,
                        )
                        if r_rag.status_code == 200:
                            st.session_state["andamiaje_rag"][paso_actual] = r_rag.json()
                    except Exception as exc:
                        st.error(f"No se pudo consultar el respaldo normativo: {exc}")
                    st.session_state["nivel_andamiaje"][paso_actual] = 2
                    st.session_state["pistas_usadas"] += 1
                    st.session_state["minutos_andamiaje"] += COSTO_TIEMPO_ANDAMIAJE_MIN
                    st.rerun()

                if ca3.button(
                    "✅ Nivel 3: Guía estructurada" if nivel_actual >= 3 else f"3️⃣ Pedir Nivel 3 (-{COSTO_TIEMPO_ANDAMIAJE_MIN} min)",
                    key=f"and_n3_{paso_actual}",
                    disabled=(nivel_actual < 2 or nivel_actual >= 3),
                    help="Desbloquea primero el Nivel 2." if nivel_actual < 2 else "Muestra criterios simultáneos de evaluación.",
                    use_container_width=True,
                ):
                    st.session_state["nivel_andamiaje"][paso_actual] = 3
                    st.session_state["pistas_usadas"] += 1
                    st.session_state["minutos_andamiaje"] += COSTO_TIEMPO_ANDAMIAJE_MIN
                    st.rerun()

                if nivel_actual >= 1:
                    st.info(f"**Nivel 1 — Pista orientadora:** {comp_info['pista_n1']}")
                if nivel_actual >= 2:
                    rag_data = st.session_state["andamiaje_rag"].get(paso_actual)
                    if rag_data:
                        st.info(f"**Nivel 2 — Respaldo normativo (RAG):**\n\n{rag_data.get('respuesta', '')}")
                        if rag_data.get("fuentes"):
                            st.caption("📄 Fuentes consultadas: " + ", ".join(rag_data["fuentes"]))
                if nivel_actual >= 3:
                    st.warning(
                        "**Nivel 3 — Guía de decisión estructurada:** Compara cada alternativa y elige "
                        "la única que protege simultáneamente (1) seguridad de personas, (2) integridad QA/QC "
                        "y (3) trazabilidad auditable ante terceros."
                    )

            # --- Selección de decisión ---
            ya_respondido = paso_actual in resultados
            opcion = st.radio(
                "Elige tu acción operativa:",
                options=[o["codigo"] for o in esc["opciones"]],
                format_func=lambda c: next(
                    f"{o['codigo']} — {o['descripcion']}" for o in esc["opciones"] if o["codigo"] == c
                ),
                key=f"radio_paso_{paso_actual}",
                disabled=ya_respondido,
            )

            if not ya_respondido:
                if st.button("✅ Registrar decisión", type="primary", key=f"btn_decidir_{paso_actual}"):
                    try:
                        r = httpx.post(
                            f"{API_URL}/simulador/decidir",
                            json={"session_id": session_id, "paso": paso_actual, "opcion": opcion},
                            timeout=10.0,
                        )
                        res = r.json()
                        if r.status_code == 200:
                            st.session_state["resultados_pasos"][paso_actual] = res
                            if res.get("estado_actual"):
                                st.session_state["estado_actual"] = res["estado_actual"]
                            st.rerun()
                        else:
                            st.error(f"HTTP {r.status_code}")
                            st.json(res)
                    except Exception as exc:
                        st.error(f"Error enviando decisión a la API: {exc}")

            # --- Retroalimentación visual accesible ---
            if ya_respondido:
                res = resultados[paso_actual]
                if res.get("requiere_supervision_humana"):
                    st.warning(
                        f"⚠️ **Supervisión humana requerida (HITL):** {res.get('accion_critica')} — "
                        "Esta acción crítica queda en punto de control para aprobación de la Persona Competente."
                    )
                if res.get("es_optima"):
                    st.success(f"✅ **Decisión óptima:** {res.get('consecuencia')}")
                else:
                    st.error(f"❌ **Decisión no óptima:** {res.get('consecuencia')}")
                st.caption(f"📄 Respaldo normativo: `{res.get('fuente_normativa')}`")

                with st.expander("Ver detalle técnico del estado (JSON)", expanded=False):
                    st.json(res.get("estado_actual", {}))

            # --- Navegación horizontal inferior ---
            st.divider()
            nav1, nav2, nav3 = st.columns([1, 2, 1])
            with nav1:
                if paso_actual > 1 and st.button("⬅️ Paso anterior", use_container_width=True):
                    st.session_state["paso_actual"] = paso_actual - 1
                    st.rerun()
            with nav3:
                if paso_actual < len(escenarios):
                    if st.button(
                        "Siguiente paso ➡️",
                        type="primary",
                        disabled=not ya_respondido,
                        use_container_width=True,
                        help="Registra tu decisión actual para habilitar el siguiente turno.",
                    ):
                        st.session_state["paso_actual"] = paso_actual + 1
                        st.rerun()
                else:
                    if st.button(
                        "🏁 Ver puntaje e informe final",
                        type="primary",
                        disabled=not ya_respondido,
                        use_container_width=True,
                    ):
                        st.session_state["ver_informe_final"] = True
                        st.rerun()