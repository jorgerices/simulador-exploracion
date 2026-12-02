"""Instrumentación de latencia por etapa y costo del flujo RAG (Core Bloque 28 / U2.5)."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TARIFA_ENTRADA_X1M_USD = 0.30
TARIFA_SALIDA_X1M_USD = 2.50


def aprox_tokens(texto: str) -> int:
    return len(texto) // 4


def calcular_costo_usd(
    tokens_entrada: int,
    tokens_salida: int,
    tarifa_entrada_x1m: float = TARIFA_ENTRADA_X1M_USD,
    tarifa_salida_x1m: float = TARIFA_SALIDA_X1M_USD,
) -> float:
    costo_in = (tokens_entrada / 1_000_000) * tarifa_entrada_x1m
    costo_out = (tokens_salida / 1_000_000) * tarifa_salida_x1m
    return round(costo_in + costo_out, 6)


def registrar_metrica_consulta(
    resultado_rag: dict[str, Any],
    pregunta: str,
    k: int,
    modo: str,
    ruta_jsonl: str | Path = "registros_latencia_costo.jsonl",
) -> dict[str, Any]:
    """Guarda una línea JSONL con tiempos por etapa, tokens y costo estimado."""
    tokens = resultado_rag.get("tokens") or {}
    in_tok = tokens.get("input_tokens") or 0
    out_tok = tokens.get("output_tokens") or 0
    costo = calcular_costo_usd(in_tok, out_tok) if tokens else None

    registro = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "modo": modo,
        "pregunta": pregunta,
        "k": k,
        "fuentes": resultado_rag.get("fuentes", []),
        "factor_crecimiento": resultado_rag.get("factor_crecimiento"),
        "tiempos_ms": resultado_rag.get("tiempos_ms", {}),
        "tiempo_total_ms": resultado_rag.get("tiempo_total_ms", 0.0),
        "tokens": tokens or None,
        "costo_estimado_usd": None if costo is None else f"{costo:.6f}",
    }

    ruta = Path(ruta_jsonl)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    return registro


if __name__ == "__main__":
    from src.rag_simulador import cargar_o_crear_indice, responder_consulta

    modo = os.getenv("MODO_EJECUCION", "simulado")
    vs, estado = cargar_o_crear_indice(modo=modo)
    preguntas = [
        "¿Cuál es la secuencia obligatoria antes de cortar un testigo DDH en el core shack?",
        "¿Cuándo debo congelar un lote de laboratorio por falla de CRM?",
        "¿Qué acciones técnicas se instruyen cuando el TCR cae bajo 80 %?",
    ]
    for p in preguntas:
        res = responder_consulta(p, vs, estado_indice=estado, k=3, modo=modo)
        reg = registrar_metrica_consulta(res, pregunta=p, k=3, modo=modo)
        print(f"k=3 | in={reg['tokens']['input_tokens']} | total={reg['tiempo_total_ms']} ms | {p[:45]}")

    # Comparación directa k=3 vs k=6 exigida por el Core Bloque 28
    p_comp = preguntas[1]
    res6 = responder_consulta(p_comp, vs, estado_indice="indice_reutilizado", k=6, modo=modo)
    reg6 = registrar_metrica_consulta(res6, pregunta=p_comp, k=6, modo=modo)
    print(f"k=6 | in={reg6['tokens']['input_tokens']} | total={reg6['tiempo_total_ms']} ms | {p_comp[:45]}")
