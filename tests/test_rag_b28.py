"""Pruebas unitarias para el Core Bloque 28 (RAG, citas, métricas, latencia y preflight)."""

from __future__ import annotations

from dataclasses import dataclass

from src.evaluador_rag import (
    CASOS_EVALUACION_EXPLORACION,
    f1_score,
    precision_at_k,
    promediar,
    recall_at_k,
)
from src.motor_simulacion import MotorSimulacionOperativa
from src.rag_simulador import formatear_contexto, responder_consulta, verificar_integridad_chunks
from src.registro_latencia import calcular_costo_usd


@dataclass
class FakeDoc:
    page_content: str
    metadata: dict


class FakeRetriever:
    def __init__(self, docs):
        self.docs = docs

    def invoke(self, query: str):
        return self.docs


def test_integridad_chunks_y_formateo_citas():
    docs = [
        FakeDoc("Un CRM fuera de ±3 DE rechaza el lote.", {"fuente": "03_control_calidad_qaqc_insercion.md"}),
        FakeDoc("Medir TCR y RQD antes de cortar.", {"fuente": "01_logueo_geologico_y_geotecnico.md"}),
    ]
    info = verificar_integridad_chunks(docs, [d.page_content for d in docs])
    assert info["n_chunks"] == 2 and info["vacios"] == []

    ctx, citas, fuentes = formatear_contexto(docs)
    assert "[1]" in ctx and "[2]" in ctx
    assert citas[1] == "03_control_calidad_qaqc_insercion.md"
    assert len(fuentes) == 2


def test_flujo_rag_mide_etapas_y_cita_fuente():
    docs = [FakeDoc("Cualquier CRM fuera de ±3 DE activa rechazo del lote.", {"fuente": "03_control_calidad_qaqc_insercion.md"})]
    res = responder_consulta(
        pregunta="¿Cuándo se rechaza un lote por CRM?",
        vectorstore=None,
        modo="simulado",
        retriever_override=FakeRetriever(docs),
    )
    assert "03_control_calidad_qaqc_insercion.md" in res["respuesta"]
    assert set(res["tiempos_ms"].keys()) == {"embed_y_busqueda", "armado_prompt", "generacion"}
    assert res["tokens"]["input_tokens"] > 0


def test_metricas_evaluacion_rag_12_casos():
    assert len(CASOS_EVALUACION_EXPLORACION) == 12
    assert precision_at_k(["a.md", "b.md"], {"a.md"}) == 0.5
    assert recall_at_k(["a.md"], {"a.md", "b.md"}) == 0.5
    assert recall_at_k(["a.md"], set()) is None
    assert f1_score(0.5, None) == 0.0
    assert promediar([1.0, None, 0.5]) == 0.75


def test_calculo_costo_y_motor_con_rag():
    assert calcular_costo_usd(1_000_000, 1_000_000) == 2.8
    motor = MotorSimulacionOperativa(
        consultar_rag=lambda q: {
            "respuesta": "Respaldo normativo [fuente: 01_logueo_geologico_y_geotecnico.md].",
            "fuentes": ["01_logueo_geologico_y_geotecnico.md"],
        }
    )
    motor.iniciar_sesion("operario_b28")
    ayuda = motor.solicitar_andamiaje("operario_b28", nivel=2)
    assert ayuda["fuentes"] == ["01_logueo_geologico_y_geotecnico.md"]
