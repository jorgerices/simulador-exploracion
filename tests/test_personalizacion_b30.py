"""Pruebas unitarias para el Core Bloque 30 (Decisión fundamentada de personalización)."""

from __future__ import annotations

from pathlib import Path

from src.decision_personalizacion import (
    RESPUESTAS_SIMULADOR_EXPLORACION,
    analisis_sensibilidad,
    generar_documento_decision,
    recomendar_estrategia,
)


def test_puntaje_y_empate_explicito_rag_peft():
    puntos, ganadoras = recomendar_estrategia(RESPUESTAS_SIMULADOR_EXPLORACION)
    assert puntos["RAG"] == 5
    assert puntos["PEFT"] == 5
    assert puntos["Fine-tuning completo"] == 1
    assert set(ganadoras) == {"RAG", "PEFT"}


def test_analisis_sensibilidad_cubre_cinco_criterios():
    sens = analisis_sensibilidad(RESPUESTAS_SIMULADOR_EXPLORACION)
    assert len(sens) == 5
    assert any(item["cambia"] for item in sens)


def test_documento_decision_tiene_cuatro_secciones(tmp_path=None):
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        ruta = Path(tmp) / "decision_personalizacion.md"
        texto = generar_documento_decision(ruta)
        assert ruta.is_file()
        for encabezado in (
            "## 1. El problema",
            "## 2. Resultado del método de decisión",
            "## 3. Técnica elegida y por qué",
            "## 4. Qué se necesita para ejecutarla",
        ):
            assert encabezado in texto
        assert "Empate detectado" in texto
