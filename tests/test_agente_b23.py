"""Pruebas unitarias para el Core Bloque 23 (Agente, herramientas, memoria y trazas)."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from src.agente_simulador import (
    _logica_calcular_tcr_rqd,
    _logica_congelar_lote,
    _logica_consultar_protocolo,
    consultar_protocolo_diccionario,
    marcar_repeticiones_sospechosas,
    registro_aprobaciones,
)
from src.motor_simulacion import MotorSimulacionOperativa


def test_herramienta_geotecnia_tcr_rqd_y_alerta():
    ok = _logica_calcular_tcr_rqd(3.0, 2.7, 2.4)
    assert "TCR = 90.0%" in ok and "RQD = 80.0%" in ok
    assert "ALERTA" not in ok

    bajo = _logica_calcular_tcr_rqd(3.0, 2.1, 1.5)
    assert "TCR = 70.0%" in bajo and "ALERTA" in bajo


def test_herramienta_protocolo_diccionario_basico():
    res = _logica_consultar_protocolo("reglas de qaqc")
    assert "CRM" in res
    sin_match = _logica_consultar_protocolo("impuesto minero en australia")
    assert "No se encontró coincidencia" in sin_match


def test_supervision_humana_aprueba_y_rechaza():
    registro_aprobaciones.clear()
    ap = _logica_congelar_lote("L-204", "CRM +3,4 DE", aprobador=lambda _: True)
    assert "CONGELADO" in ap
    assert registro_aprobaciones[-1]["aprobado"] is True

    re = _logica_congelar_lote("L-205", "Blanco > 3xLD", aprobador=lambda _: False)
    assert "NO aprobado" in re
    assert registro_aprobaciones[-1]["aprobado"] is False


def test_motor_simulacion_con_diccionario_pre_rag():
    motor = MotorSimulacionOperativa(consultar_rag=consultar_protocolo_diccionario)
    motor.iniciar_sesion("operario_b23")
    r1 = motor.evaluar_decision("operario_b23", "A")
    assert r1["es_optima"] is True
    assert r1["estado_actualizado"]["puntaje_total"] == 25


def test_detector_repeticiones_sospechosas():
    with tempfile.TemporaryDirectory() as tmp:
        ruta = Path(tmp) / "trazas.jsonl"
        lineas = [
            {
                "session_id": "s_normal",
                "acciones": [{"herramienta": "calcular_tcr_rqd"}],
            },
            {
                "session_id": "s_bucle",
                "acciones": [
                    {"herramienta": "consultar_protocolo_basico"},
                    {"herramienta": "consultar_protocolo_basico"},
                ],
            },
        ]
        ruta.write_text("\n".join(json.dumps(x) for x in lineas) + "\n", encoding="utf-8")
        hallazgos = marcar_repeticiones_sospechosas(str(ruta))
        assert len(hallazgos) == 1
        assert "s_bucle" in hallazgos[0]
