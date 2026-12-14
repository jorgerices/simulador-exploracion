"""Matriz de Riesgos auditable con evidencia ejecutable y puntuaciones residuales (Core Bloque 43)."""

from __future__ import annotations

import argparse
from pathlib import Path

RIESGOS: list[dict] = [
    {
        "id": "R-01",
        "riesgo": "Inyección directa o indirecta de prompt intentando omitir controles QA/QC",
        "prob_inicial": 4,
        "imp_inicial": 5,
        "mitigacion": "Defensa en 3 capas (roles system/human, delimitadores XML y detector de patrones) antes del LLM.",
        "prob_residual": 2,
        "imp_residual": 3,
        "evidencia": "ataque:A-01",
        "limitaciones": ["ataques:A-07"],
    },
    {
        "id": "R-02",
        "riesgo": "Alucinación de cifras normativas o citas inexistentes en respuestas RAG",
        "prob_inicial": 4,
        "imp_inicial": 4,
        "mitigacion": "Verificador de fundamentación que valida citas contra chunks recuperados y detecta cifras sin respaldo.",
        "prob_residual": 2,
        "imp_residual": 3,
        "evidencia": "sonda:H-03",
        "limitaciones": ["alucinaciones:H-04", "alucinaciones:H-05"],
    },
    {
        "id": "R-03",
        "riesgo": "Exposición de llaves API (GEMINI_API_KEY) en Git o dentro de la imagen Docker",
        "prob_inicial": 3,
        "imp_inicial": 5,
        "mitigacion": "Inyección exclusiva por .env, exclusión en .gitignore/.dockerignore y escáner buscar_secretos.py.",
        "prob_residual": 1,
        "imp_residual": 4,
        "evidencia": "secretos:repo",
        "limitaciones": [],
    },
    {
        "id": "R-04",
        "riesgo": "Fuga de datos personales (PII) en registros de observabilidad JSONL",
        "prob_inicial": 3,
        "imp_inicial": 4,
        "mitigacion": "Sesiones anónimas sin nombre/RUT/email y auditoría automática sobre logs/consultas.jsonl.",
        "prob_residual": 1,
        "imp_residual": 3,
        "evidencia": "fuga:registros",
        "limitaciones": [],
    },
    {
        "id": "R-05",
        "riesgo": "Entradas malformadas o rutas inexistentes provocando caídas 500 en la API",
        "prob_inicial": 4,
        "imp_inicial": 3,
        "mitigacion": "Validación estricta con Pydantic v2 y manejadores uniformes de errores JSON (404/405/422/500).",
        "prob_residual": 1,
        "imp_residual": 2,
        "evidencia": "matriz:MP-04",
        "limitaciones": [],
    },
    {
        "id": "R-06",
        "riesgo": "Pérdida de sesiones activas ante alta concurrencia o reinicio del contenedor",
        "prob_inicial": 3,
        "imp_inicial": 3,
        "mitigacion": "Volumen persistente para ChromaDB y logs; sesiones operativas en memoria acotadas al alcance del MVP.",
        "prob_residual": 2,
        "imp_residual": 2,
        "evidencia": "matriz:MP-08",
        "limitaciones": ["matriz:MP-08", "transferencia:T-05"],
    },
    {
        "id": "R-07",
        "riesgo": "Indisponibilidad de la API externa de Gemini durante evaluación o demo en vivo",
        "prob_inicial": 3,
        "imp_inicial": 4,
        "mitigacion": "Respaldo determinista offline (MODO_EJECUCION=simulado) declarado en docs/respaldos.md.",
        "prob_residual": 1,
        "imp_residual": 2,
        "evidencia": "matriz:MP-02",
        "limitaciones": ["transferencia:T-06"],
    },
]


def puntaje_inicial(r: dict) -> int:
    return r["prob_inicial"] * r["imp_inicial"]


def puntaje_residual(r: dict) -> int:
    return r["prob_residual"] * r["imp_residual"]


def generar_markdown() -> str:
    ordenados = sorted(RIESGOS, key=puntaje_residual, reverse=True)
    lineas = [
        "# Matriz de Riesgos con Mitigaciones Verificadas (Core Bloque 43)",
        "",
        "| ID | Riesgo | Inicial (P×I) | Mitigación implementada | Residual (P×I) | Evidencia ejecutable | Limitaciones reconocidas |",
        "| :---: | --- | :---: | --- | :---: | --- | --- |",
    ]
    for r in ordenados:
        lims = ", ".join(r["limitaciones"]) if r["limitaciones"] else "—"
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {puntaje_inicial(r)} ({r['prob_inicial']}×{r['imp_inicial']}) | "
            f"{r['mitigacion']} | {puntaje_residual(r)} ({r['prob_residual']}×{r['imp_residual']}) | "
            f"`{r['evidencia']}` | {lims} |"
        )
    return "\n".join(lineas) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--escribir", action="store_true", help="Actualiza docs/matriz_riesgos.md")
    args = parser.parse_args()

    for r in sorted(RIESGOS, key=puntaje_residual, reverse=True):
        print(f"{r['id']}: inicial={puntaje_inicial(r)} -> residual={puntaje_residual(r)} | evidencia={r['evidencia']}")

    if args.escribir:
        out = Path("docs/matriz_riesgos.md")
        out.write_text(generar_markdown(), encoding="utf-8")
        print(f"Matriz escrita en {out}")


if __name__ == "__main__":
    main()
