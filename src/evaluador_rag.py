"""Evaluación cuantitativa de recuperación RAG: Precision@k, Recall@k y F1 (Bloque 27 / Gate 2).

Incluye un conjunto de 12 preguntas etiquetadas de antemano sobre los 6 protocolos
de geología de exploración, logueo y QA/QC (incluyendo un caso negativo fuera de corpus).
"""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any


CASOS_EVALUACION_EXPLORACION: list[dict[str, Any]] = [
    {
        "pregunta": "¿Cuál es la secuencia obligatoria antes de cortar un testigo DDH en el core shack?",
        "fuentes_relevantes": {"01_logueo_geologico_y_geotecnico.md"},
    },
    {
        "pregunta": "¿Qué discrepancia máxima en los tacos de metraje (run blocks) activa una alerta?",
        "fuentes_relevantes": {"01_logueo_geologico_y_geotecnico.md"},
    },
    {
        "pregunta": "¿Cómo se deben registrar los tramos sin recuperación de testigo durante el logueo?",
        "fuentes_relevantes": {"01_logueo_geologico_y_geotecnico.md"},
    },
    {
        "pregunta": "¿Se puede cruzar un contacto entre roca estéril y mineralizada dentro de la misma muestra?",
        "fuentes_relevantes": {"02_protocolo_muestreo_y_corte_testigos.md"},
    },
    {
        "pregunta": "¿Qué mitad del testigo half-core debe enviarse al laboratorio para evitar sesgo de selección?",
        "fuentes_relevantes": {"02_protocolo_muestreo_y_corte_testigos.md"},
    },
    {
        "pregunta": "¿Cómo se limpia el disco de la sierra tras cortar una zona de alta ley visual?",
        "fuentes_relevantes": {"02_protocolo_muestreo_y_corte_testigos.md"},
    },
    {
        "pregunta": "¿Qué porcentaje de muestras de control QA/QC debe insertarse en cada lote y dónde van los blancos gruesos?",
        "fuentes_relevantes": {"03_control_calidad_qaqc_insercion.md"},
    },
    {
        "pregunta": "¿Cuál es el criterio de desviaciones estándar de un CRM que obliga a rechazar y congelar un lote?",
        "fuentes_relevantes": {"03_control_calidad_qaqc_insercion.md"},
    },
    {
        "pregunta": "¿Qué datos está prohibido escribir en las bolsas de muestras enviadas al laboratorio externo?",
        "fuentes_relevantes": {"04_cadena_de_custodia_y_despacho.md"},
    },
    {
        "pregunta": "¿Qué acciones técnicas debe instruir el geólogo cuando la recuperación TCR cae bajo 80 %?",
        "fuentes_relevantes": {"05_manejo_anomalias_y_sondaje_en_terreno.md"},
    },
    {
        "pregunta": "¿Qué EPP es obligatorio contra sílice cristalina en sala de corte y a qué distancia se suspende por tormenta eléctrica?",
        "fuentes_relevantes": {"06_seguridad_terreno_y_etica_reporte.md"},
    },
    {
        "pregunta": "¿Cuál es la tarifa vigente del impuesto específico a la minería en Australia Occidental?",
        "fuentes_relevantes": set(),  # Caso fuera de corpus: recall esperado = None
    },
]


def precision_at_k(recuperados: list[str], relevantes: set[str]) -> float:
    """Fracción de elementos recuperados que son relevantes (0.0 si lista vacía)."""
    if not recuperados:
        return 0.0
    acertados = [item for item in recuperados if item in relevantes]
    return len(acertados) / len(recuperados)


def recall_at_k(recuperados: list[str], relevantes: set[str]) -> float | None:
    """Fracción de relevantes recuperados (None si no existen relevantes en el corpus)."""
    if not relevantes:
        return None
    acertados = [item for item in set(recuperados) if item in relevantes]
    return len(acertados) / len(relevantes)


def f1_score(precision: float, recall: float | None) -> float:
    """Media armónica entre precisión y exhaustividad."""
    if recall is None or (precision + recall) == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


def promediar(valores: list[float | None]) -> float:
    """Promedia ignorando valores None y evitando división por cero."""
    validos = [v for v in valores if v is not None]
    return sum(validos) / len(validos) if validos else 0.0


def evaluar_recuperacion(
    retriever: Any,
    casos: list[dict[str, Any]] = CASOS_EVALUACION_EXPLORACION,
    k: int = 3,
) -> tuple[list[dict[str, Any]], float, float]:
    """Evalúa precisión, recall y F1 sobre cada caso usando la fuente recuperada."""
    resultados: list[dict[str, Any]] = []
    for caso in casos:
        chunks = retriever.invoke(caso["pregunta"])[:k]
        fuentes_rec = [(c.metadata or {}).get("fuente", "desconocida") for c in chunks]
        relevantes = caso["fuentes_relevantes"]
        p = precision_at_k(fuentes_rec, relevantes)
        r = recall_at_k(fuentes_rec, relevantes)
        f1 = f1_score(p, r)
        resultados.append(
            {
                "pregunta": caso["pregunta"],
                "fuentes_recuperadas": fuentes_rec,
                "precision": round(p, 3),
                "recall": None if r is None else round(r, 3),
                "f1": round(f1, 3),
            }
        )

    p_prom = round(promediar([r["precision"] for r in resultados]), 3)
    r_prom = round(promediar([r["recall"] for r in resultados]), 3)
    return resultados, p_prom, r_prom


def guardar_reporte(
    ruta_archivo: str | Path,
    resultados: list[dict[str, Any]],
    p_prom: float,
    r_prom: float,
    k: int = 3,
    chunk_size: int = 450,
    chunk_overlap: int = 70,
    modo: str = "simulado",
) -> None:
    """Guarda un reporte reproducible con fecha y configuración para comparar iteraciones."""
    ruta = Path(ruta_archivo)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", encoding="utf-8") as f:
        f.write(f"Fecha: {date.today()}\n")
        f.write(f"Modo: {modo} | Configuracion: k={k}, chunk_size={chunk_size}, chunk_overlap={chunk_overlap}\n")
        f.write(f"Resumen: Precision@{k} promedio = {p_prom:.3f} | Recall@{k} promedio = {r_prom:.3f}\n\n")
        for r in resultados:
            rec_txt = "n/a" if r["recall"] is None else f"{r['recall']:.2f}"
            f.write(f"P={r['precision']:.2f} | R={rec_txt} | F1={r['f1']:.2f} | {r['pregunta']}\n")


if __name__ == "__main__":
    import os
    from src.rag_simulador import cargar_o_crear_indice

    modo = os.getenv("MODO_EJECUCION", "simulado")
    vs, _ = cargar_o_crear_indice(modo=modo)
    retriever = vs.as_retriever(search_kwargs={"k": 3})
    resultados, p_prom, r_prom = evaluar_recuperacion(retriever, k=3)
    guardar_reporte("docs/resultados_evaluacion_rag.txt", resultados, p_prom, r_prom, k=3, modo=modo)
    print(f"Evaluación completada ({modo}): P@3={p_prom:.3f}, R@3={r_prom:.3f}")
