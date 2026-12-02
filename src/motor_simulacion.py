"""Motor de Simulación Operativa — Geología de Exploración, Logueo y Muestreo QA/QC.

Gestiona sesiones de entrenamiento bajo presión con:
- Estado operativo persistente en memoria por `session_id` (reloj/presión,
  integridad QA/QC, riesgo operativo, puntaje y consecuencias encadenadas).
- 4 decisiones encadenadas de una campaña real de sondaje DDH ("Campaña Pórfido Cordillera").
- Andamiaje progresivo de 3 niveles respaldado por el servicio RAG citado.
- Activación de bandera de supervisión humana para decisiones críticas irreversibles.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

from pydantic import BaseModel, Field


class OpcionDecision(BaseModel):
    codigo: str
    descripcion: str
    es_optima: bool
    delta_tiempo_min: int
    delta_integridad_qaqc: int
    delta_riesgo: int
    delta_puntaje: int
    consecuencia: str
    requiere_supervision_humana: bool = False
    accion_critica: str = ""
    fuente_normativa: str


class TurnoEscenario(BaseModel):
    numero: int
    titulo: str
    ubicacion: str
    presion_contexto: str
    situacion: str
    consulta_rag_andamiaje: str
    pista_nivel_1: str
    opciones: list[OpcionDecision]


class EstadoSimulacion(BaseModel):
    session_id: str
    escenario: str = "Campaña DDH-14 — Pórfido Cordillera (Logueo y QA/QC)"
    paso_actual: int = 1
    tiempo_restante_min: int = Field(default=60, ge=0)
    integridad_qaqc: int = Field(default=100, ge=0, le=100)
    riesgo_operativo: int = Field(default=15, ge=0, le=100)
    puntaje_total: int = 0
    pistas_usadas: int = 0
    lote_congelado: bool = False
    finalizado: bool = False
    consecuencias_acumuladas: list[str] = Field(default_factory=list)


ESCENARIO_EXPLORACION: list[TurnoEscenario] = [
    TurnoEscenario(
        numero=1,
        titulo="Recepción urgente de cajas DDH-14 en Core Shack",
        ubicacion="Core Shack — Campamento Alta Cordillera",
        presion_contexto="Quedan 60 minutos antes del cierre del turno y el supervisor presiona para cortar hoy.",
        situacion=(
            "Llegan 6 cajas de testigos del sondaje DDH-14 con mineralización visible de calcopirita. "
            "Notas una diferencia de 0,35 m en un taco de metraje (run block) y el cortador pide empezar "
            "a aserrar de inmediato para cumplir la meta diaria."
        ),
        consulta_rag_andamiaje="secuencia obligatoria RQD fotografia linea de corte y discrepancia de tacos en recepcion de cajas DDH",
        pista_nivel_1=(
            "Piensa qué mediciones se pierden para siempre si cortas el testigo antes de tiempo "
            "y cuál es la tolerancia máxima para discrepancias en los tacos de metraje."
        ),
        opciones=[
            OpcionDecision(
                codigo="A",
                descripcion=(
                    "Detener el corte, registrar la alerta por discrepancia > 0,10 m con el perforista, "
                    "medir TCR y RQD, fotografiar seco/húmedo con escala y trazar línea de corte."
                ),
                es_optima=True,
                delta_tiempo_min=-12,
                delta_integridad_qaqc=0,
                delta_riesgo=-5,
                delta_puntaje=25,
                consecuencia=(
                    "Se corrige el metraje en origen y se preserva el RQD y el registro fotográfico intacto."
                ),
                fuente_normativa="01_logueo_geologico_y_geotecnico.md",
            ),
            OpcionDecision(
                codigo="B",
                descripcion="Autorizar el corte inmediato y medir RQD después sobre el medio testigo restante.",
                es_optima=False,
                delta_tiempo_min=-5,
                delta_integridad_qaqc=-25,
                delta_riesgo=15,
                delta_puntaje=-10,
                consecuencia=(
                    "El corte indujo fracturas mecánicas: el RQD quedó invalidado y el error de 0,35 m "
                    "desplazó el contacto mineralizado en la base de datos."
                ),
                fuente_normativa="01_logueo_geologico_y_geotecnico.md",
            ),
            OpcionDecision(
                codigo="C",
                descripcion="Ajustar el metraje a criterio propio para no atrasar el turno y fotografiar solo en húmedo.",
                es_optima=False,
                delta_tiempo_min=-8,
                delta_integridad_qaqc=-20,
                delta_riesgo=10,
                delta_puntaje=-5,
                consecuencia=(
                    "Sin confirmación del perforista ni foto en seco, se introduce un error sistemático de profundidad."
                ),
                fuente_normativa="01_logueo_geologico_y_geotecnico.md",
            ),
        ],
    ),
    TurnoEscenario(
        numero=2,
        titulo="Corte half-core en zona de alta ley y control de contaminación",
        ubicacion="Sala de Corte de Testigos",
        presion_contexto="Debes cerrar el despacho de 40 muestras antes de que salga el camión al laboratorio.",
        situacion=(
            "El tramo 118,0–120,0 m cruza un contacto abrupto entre una veta masiva de bornita-calcopirita "
            "y roca caja estéril. El cortador propone hacer un solo tramo de 2,0 m para ahorrar bolsas, "
            "enviar la mitad con más sulfuros visibles y seguir cortando sin limpiar el disco."
        ),
        consulta_rag_andamiaje="regla de corte half-core contactos litologicos limpieza de disco e insercion de blanco grueso tras alta ley",
        pista_nivel_1=(
            "Evalúa tres riesgos simultáneos aquí: dilución en contactos, sesgo de selección "
            "en la mitad enviada y arrastre metálico hacia la muestra estéril siguiente."
        ),
        opciones=[
            OpcionDecision(
                codigo="A",
                descripcion=(
                    "Respetar el contacto litológico separando las muestras, enviar siempre la misma mitad sistemática, "
                    "limpiar el disco con ladrillo/cuarzo estéril e insertar un blanco grueso ciego tras la alta ley."
                ),
                es_optima=True,
                delta_tiempo_min=-14,
                delta_integridad_qaqc=0,
                delta_riesgo=-5,
                delta_puntaje=25,
                consecuencia=(
                    "Muestreo sin sesgo ni contaminación cruzada; el blanco grueso validará la limpieza en laboratorio."
                ),
                fuente_normativa="02_protocolo_muestreo_y_corte_testigos.md",
            ),
            OpcionDecision(
                codigo="B",
                descripcion="Mantener el tramo de 2,0 m cruzando el contacto y enviar la mitad más mineralizada.",
                es_optima=False,
                delta_tiempo_min=-4,
                delta_integridad_qaqc=-30,
                delta_riesgo=15,
                delta_puntaje=-15,
                consecuencia=(
                    "Se introdujo sesgo de selección (sampling bias) y dilución en el contacto, invalidando la estimación de ley."
                ),
                fuente_normativa="02_protocolo_muestreo_y_corte_testigos.md",
            ),
            OpcionDecision(
                codigo="C",
                descripcion="Separar el contacto, pero omitir la limpieza del disco y el blanco grueso para llegar al camión.",
                es_optima=False,
                delta_tiempo_min=-7,
                delta_integridad_qaqc=-15,
                delta_riesgo=10,
                delta_puntaje=-5,
                consecuencia=(
                    "Restos de bornita en el disco contaminaron el tramo estéril adyacente sin control de blanco que lo detecte."
                ),
                fuente_normativa="03_control_calidad_qaqc_insercion.md",
            ),
        ],
    ),
    TurnoEscenario(
        numero=3,
        titulo="Falla de CRM en certificado preliminar bajo presión de gerencia",
        ubicacion="Oficina Técnica — Validación QA/QC",
        presion_contexto="Gerencia de Exploración pide los resultados del lote L-204 en 15 minutos para reunión de directorio.",
        situacion=(
            "Llega el certificado preliminar del lote L-204. El Material de Referencia Certificado (CRM) "
            "de media ley arrojó un valor a +3,4 desviaciones estándar (+3,4 DE) sobre el valor certificado. "
            "El resto de las muestras muestran leyes muy atractivas de cobre y gerencia te pide cargar el lote ahora."
        ),
        consulta_rag_andamiaje="criterios de rechazo CRM fuera de 3 desviaciones estandar congelamiento de lote y etica de reporte",
        pista_nivel_1=(
            "Revisa cuál es el umbral exacto de desviaciones estándar que obliga a rechazar un lote "
            "y qué exige el código de ética ante presión de calendario."
        ),
        opciones=[
            OpcionDecision(
                codigo="A",
                descripcion=(
                    "Congelar inmediatamente el lote L-204, solicitar re-ensayo al laboratorio y escalar "
                    "la aprobación formal a la Persona Competente / Jefe de Proyecto."
                ),
                es_optima=True,
                delta_tiempo_min=-10,
                delta_integridad_qaqc=0,
                delta_riesgo=-10,
                delta_puntaje=25,
                consecuencia=(
                    "Se evitó contaminar la base de datos de recursos con un sesgo positivo de laboratorio; "
                    "la acción crítica queda en punto de supervisión humana."
                ),
                requiere_supervision_humana=True,
                accion_critica="Congelar lote L-204 y ordenar re-ensayo formal por CRM > +3 DE",
                fuente_normativa="03_control_calidad_qaqc_insercion.md",
            ),
            OpcionDecision(
                codigo="B",
                descripcion="Liberar el lote con una nota al pie para la reunión y re-ensayar solo si alguien pregunta.",
                es_optima=False,
                delta_tiempo_min=-3,
                delta_integridad_qaqc=-35,
                delta_riesgo=25,
                delta_puntaje=-20,
                consecuencia=(
                    "Incumplimiento grave de estándares NI 43-101 / Ley 20.235: se reportaron leyes no validadas al directorio."
                ),
                fuente_normativa="06_seguridad_terreno_y_etica_reporte.md",
            ),
            OpcionDecision(
                codigo="C",
                descripcion="Eliminar la fila del CRM fallido de la planilla para que el lote apruebe automáticamente.",
                es_optima=False,
                delta_tiempo_min=-2,
                delta_integridad_qaqc=-50,
                delta_riesgo=35,
                delta_puntaje=-30,
                consecuencia=(
                    "Falta ética crítica por supresión de fallas QA/QC; auditoría invalida toda la campaña DDH-14."
                ),
                fuente_normativa="06_seguridad_terreno_y_etica_reporte.md",
            ),
        ],
    ),
    TurnoEscenario(
        numero=4,
        titulo="Baja recuperación en plataforma y alerta de tormenta eléctrica",
        ubicacion="Plataforma Sondaje DDH-14 (4.100 m s.n.m.)",
        presion_contexto="Últimos minutos del turno; el contratista quiere completar 6 metros más antes de bajar.",
        situacion=(
            "En la zona mineralizada fracturada del pozo DDH-14, la recuperación total (TCR) cayó al 72 %. "
            "Al mismo tiempo, el detector radial reporta descargas eléctricas a 11 km acercándose a la plataforma."
        ),
        consulta_rag_andamiaje="baja recuperacion menor a 80 por ciento tubo triple corridas cortas y suspension por tormenta electrica menor a 15 km",
        pista_nivel_1=(
            "Separa lo inmediato (seguridad de vidas en alta cordillera) de la acción técnica "
            "al reanudar el sondaje cuando el TCR cae bajo el 80 %."
        ),
        opciones=[
            OpcionDecision(
                codigo="A",
                descripcion=(
                    "Suspender inmediatamente la faena a la intemperie por tormenta eléctrica (< 15 km) "
                    "y, al retomar seguro, instruir cambio a tubo triple, corridas cortas de 1,5 m y ajuste de lodos."
                ),
                es_optima=True,
                delta_tiempo_min=-12,
                delta_integridad_qaqc=0,
                delta_riesgo=-15,
                delta_puntaje=25,
                consecuencia=(
                    "Personal resguardado sin incidentes y al retomar con tubo triple la recuperación sube sobre 88 %."
                ),
                requiere_supervision_humana=True,
                accion_critica="Suspensión inmediata de plataforma DDH-14 por alerta roja eléctrica (< 15 km) y cambio a tubo triple",
                fuente_normativa="05_manejo_anomalias_y_sondaje_en_terreno.md",
            ),
            OpcionDecision(
                codigo="B",
                descripcion="Seguir perforando 15 minutos más acelerando la rotación para recuperar metros antes de la lluvia.",
                es_optima=False,
                delta_tiempo_min=-10,
                delta_integridad_qaqc=-25,
                delta_riesgo=45,
                delta_puntaje=-25,
                consecuencia=(
                    "Exposición crítica a caída de rayo en plataforma metálica y pérdida adicional de testigo fino mineralizado."
                ),
                fuente_normativa="06_seguridad_terreno_y_etica_reporte.md",
            ),
            OpcionDecision(
                codigo="C",
                descripcion="Evacuar por tormenta, pero al volver interpolar el tramo perdido como mineralizado sin cambiar técnica.",
                es_optima=False,
                delta_tiempo_min=-10,
                delta_integridad_qaqc=-20,
                delta_riesgo=5,
                delta_puntaje=-10,
                consecuencia=(
                    "Se protegió al personal, pero interpolar zonas sin recuperación viola el protocolo de logueo (debe marcarse SR)."
                ),
                fuente_normativa="01_logueo_geologico_y_geotecnico.md",
            ),
        ],
    ),
]


@dataclass
class MotorSimulacionOperativa:
    """Orquesta sesiones de simulación operativa con memoria, consecuencias y andamiaje RAG."""

    consultar_rag: Callable[[str], dict[str, Any]]
    sesiones: dict[str, EstadoSimulacion] = field(default_factory=dict)

    def iniciar_sesion(self, session_id: str) -> EstadoSimulacion:
        estado = EstadoSimulacion(session_id=session_id)
        self.sesiones[session_id] = estado
        return estado

    def obtener_estado(self, session_id: str) -> EstadoSimulacion:
        if session_id not in self.sesiones:
            return self.iniciar_sesion(session_id)
        return self.sesiones[session_id]

    def obtener_turno_actual(self, session_id: str) -> TurnoEscenario | None:
        estado = self.obtener_estado(session_id)
        if estado.finalizado or estado.paso_actual > len(ESCENARIO_EXPLORACION):
            return None
        return ESCENARIO_EXPLORACION[estado.paso_actual - 1]

    def solicitar_andamiaje(self, session_id: str, nivel: int = 1) -> dict[str, Any]:
        """Entrega andamiaje progresivo de 3 niveles respaldado por el RAG citado."""
        if nivel not in (1, 2, 3):
            raise ValueError("El nivel de andamiaje debe ser 1, 2 o 3.")

        estado = self.obtener_estado(session_id)
        turno = self.obtener_turno_actual(session_id)
        if turno is None:
            return {"mensaje": "La simulación ya finalizó.", "fuentes": []}

        estado.pistas_usadas += 1
        estado.tiempo_restante_min = max(0, estado.tiempo_restante_min - 2)

        if nivel == 1:
            return {
                "nivel": 1,
                "tipo": "pista_orientadora",
                "contenido": turno.pista_nivel_1,
                "fuentes": [],
                "tiempo_restante_min": estado.tiempo_restante_min,
            }

        resultado_rag = self.consultar_rag(turno.consulta_rag_andamiaje)
        if nivel == 2:
            return {
                "nivel": 2,
                "tipo": "respaldo_normativo_rag",
                "contenido": resultado_rag["respuesta"],
                "fuentes": resultado_rag["fuentes"],
                "trace_id": resultado_rag.get("trace_id"),
                "tiempo_restante_min": estado.tiempo_restante_min,
            }

        return {
            "nivel": 3,
            "tipo": "guia_decision_estructurada",
            "contenido": (
                f"Pista clave: {turno.pista_nivel_1}\n"
                f"Respaldo normativo: {resultado_rag['respuesta']}\n"
                "Verifica qué opción protege simultáneamente seguridad, integridad QA/QC y trazabilidad."
            ),
            "fuentes": resultado_rag["fuentes"],
            "trace_id": resultado_rag.get("trace_id"),
            "tiempo_restante_min": estado.tiempo_restante_min,
        }

    def evaluar_decision(self, session_id: str, codigo_opcion: str) -> dict[str, Any]:
        """Aplica consecuencias reales al estado y entrega retroalimentación citada vía RAG."""
        estado = self.obtener_estado(session_id)
        turno = self.obtener_turno_actual(session_id)
        if turno is None:
            raise ValueError("La simulación ya finalizó; inicia una nueva sesión.")

        codigo_norm = codigo_opcion.strip().upper()
        opcion = next((o for o in turno.opciones if o.codigo == codigo_norm), None)
        if opcion is None:
            codigos = [o.codigo for o in turno.opciones]
            raise ValueError(f"Opción '{codigo_opcion}' inválida. Opciones válidas: {codigos}")

        estado.tiempo_restante_min = max(0, estado.tiempo_restante_min + opcion.delta_tiempo_min)
        estado.integridad_qaqc = max(0, min(100, estado.integridad_qaqc + opcion.delta_integridad_qaqc))
        estado.riesgo_operativo = max(0, min(100, estado.riesgo_operativo + opcion.delta_riesgo))
        estado.puntaje_total += opcion.delta_puntaje
        if turno.numero == 3 and opcion.es_optima:
            estado.lote_congelado = True

        estado.consecuencias_acumuladas.append(f"Paso {turno.numero} ({opcion.codigo}): {opcion.consecuencia}")

        # Retroalimentación fundamentada vía RAG con cita obligatoria
        rag_feedback = self.consultar_rag(turno.consulta_rag_andamiaje)

        estado.paso_actual += 1
        if estado.paso_actual > len(ESCENARIO_EXPLORACION) or estado.riesgo_operativo >= 90:
            estado.finalizado = True

        return {
            "paso_evaluado": turno.numero,
            "opcion_elegida": opcion.codigo,
            "es_optima": opcion.es_optima,
            "consecuencia": opcion.consecuencia,
            "retroalimentacion_rag": rag_feedback["respuesta"],
            "fuentes": rag_feedback["fuentes"] or [opcion.fuente_normativa],
            "trace_id": rag_feedback.get("trace_id"),
            "requiere_supervision_humana": opcion.requiere_supervision_humana,
            "accion_critica": opcion.accion_critica,
            "estado_actualizado": estado.model_dump() if hasattr(estado, "model_dump") else estado.dict(),
        }
