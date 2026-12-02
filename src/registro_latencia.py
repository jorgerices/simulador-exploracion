"""Instrumentación de latencia por etapa y costo real del flujo RAG (Bloque 28 / Gate 2)."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


TARIFA_ENTRADA_X1M_USD = 0.30
TARIFA_SALIDA_X1M_USD = 2.50


def aprox_tokens(texto: str) -> int:
    """Heurística referencial (~4 caracteres por token en español/inglés)."""
    return len(texto) // 4


def calcular_costo_usd(
    tokens_entrada: int,
    tokens_salida: int,
    tarifa_entrada_x1m: float = TARIFA_ENTRADA_X1M_USD,
    tarifa_salida_x1m: float = TARIFA_SALIDA_X1M_USD,
) -> float:
    """Calcula el costo monetario en USD a partir de tokens de entrada y salida."""
    costo_in = (tokens_entrada / 1_000_000) * tarifa_entrada_x1m
    costo_out = (tokens_salida / 1_000_000) * tarifa_salida_x1m
    return round(costo_in + costo_out, 6)


def registrar_metrica_consulta(
    resultado_rag: dict[str, Any],
    pregunta_len: int,
    k: int,
    modo: str,
    ruta_jsonl: str | Path = "logs/registro_latencia_costo.jsonl",
) -> dict[str, Any]:
    """Guarda una línea JSONL con latencias por etapa, tokens y costo (sin texto crudo)."""
    tokens = resultado_rag.get("tokens") or {}
    in_tok = tokens.get("input_tokens") or 0
    out_tok = tokens.get("output_tokens") or 0
    costo = calcular_costo_usd(in_tok, out_tok) if tokens else None

    registro = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "trace_id": resultado_rag.get("trace_id"),
        "modo": modo,
        "pregunta_len": pregunta_len,
        "k": k,
        "n_fuentes": len(resultado_rag.get("fuentes", [])),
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
    pregunta = "¿Cuándo debo congelar un lote de laboratorio por falla de CRM y qué pasa con los blancos gruesos?"
    for k_val in (3, 6):
        res = responder_consulta(pregunta, vs, estado_indice=estado, k=k_val, modo=modo)
        reg = registrar_metrica_consulta(res, pregunta_len=len(pregunta), k=k_val, modo=modo)
        print(f"k={k_val} | tokens={reg['tokens']} | total={reg['tiempo_total_ms']} ms | costo=${reg['costo_estimado_usd']}")
