"""Matriz de riesgos de IA Generativa para el Simulador de Exploración Geológica (Bloque 32 / Gate 2).

Incluye 6 riesgos concretos del dominio minero-geológico, cálculo de puntaje
(probabilidad x impacto), categorización, análisis de sensibilidad `[AL LIMITE]`
y vínculo explícito con mitigaciones implementadas y puntos de supervisión humana.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any


RIESGOS_SIMULADOR: list[dict[str, Any]] = [
    {
        "riesgo": "Inyección de prompt indirecta en bitácoras o protocolos externos indexados para aprobar un lote QA/QC fallido",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Filtro de patrones sobre Document.page_content + delimitadores <contexto_referencia> + separación System/Human (Bloque 31, src/seguridad.py)",
        "punto_supervision": "Congelamiento automático (SIN_CONTEXTO) y revisión humana del documento marcado antes de reindexar",
    },
    {
        "riesgo": "Filtración de PII (correos, RUT o nombres de operarios/estudiantes) en logs de auditoría en texto plano",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": "Logging JSON estructurado con longitudes y huellas SHA-256 en vez de texto crudo (Bloque 31, src/observabilidad.py)",
        "punto_supervision": "Auditoría periódica con test_3_logs_sin_contenido_crudo y control de acceso a logs/",
    },
    {
        "riesgo": "Alucinación de umbrales QA/QC (ej. desviaciones estándar de CRM) o pasos de seguridad LOTO sin respaldo documental",
        "probabilidad": 3,
        "impacto": 4,
        "mitigacion": "Citación obligatoria [fuente: ...] + corte SIN_CONTEXTO si el contexto recuperado es insuficiente (Bloque 26, src/rag_simulador.py)",
        "punto_supervision": "Validación por Persona Competente / instructor antes de publicar nuevos escenarios en el simulador (src/grafo_supervision.py)",
    },
    {
        "riesgo": "Ejecución autónoma de decisiones operativas irreversibles (congelamiento formal de lote o detención de campaña) sin autorización",
        "probabilidad": 3,
        "impacto": 4,
        "mitigacion": "Grafo LangGraph con interrupt() y Command(resume=True/False) que exige aprobación de Persona Competente (Bloque 32, src/grafo_supervision.py)",
        "punto_supervision": "Punto de supervisión obligatorio en crear_grafo_accion_critica_qaqc() con thread_id único",
    },
    {
        "riesgo": "Despliegue de una nueva versión de prompt del simulador que degrade el andamiaje o elimine la regla anti-inyección",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "Versionado con huella SHA-256 y diff_prompts + grafo de aprobación de despliegue (Bloque 32, src/registro_prompts.py y src/grafo_supervision.py)",
        "punto_supervision": "Aprobación explícita en crear_grafo_despliegue_prompt() revisando el diff antes de activar",
    },
    {
        "riesgo": "Respuestas basadas en protocolos obsoletos por no reindexar un cambio en estándares de muestreo o seguridad",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Actualización incremental del índice Chroma usando IDs explícitos y prefijos por documento (Bloque 25, src/rag_simulador.py)",
        "punto_supervision": "Revisión trimestral del inventario de corpus por el coordinador técnico",
    },
]


def puntaje_riesgo(probabilidad: int, impacto: int) -> int:
    return probabilidad * impacto


def categoria_riesgo(puntaje: int) -> str:
    if puntaje >= 15:
        return "CRITICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"


def esta_en_el_limite(probabilidad: int, impacto: int) -> bool:
    """Indica si variar en ±1 la probabilidad o el impacto cambia la categoría del riesgo."""
    categoria_actual = categoria_riesgo(puntaje_riesgo(probabilidad, impacto))
    vecinos = [
        (probabilidad + 1, impacto),
        (probabilidad - 1, impacto),
        (probabilidad, impacto + 1),
        (probabilidad, impacto - 1),
    ]
    for p2, i2 in vecinos:
        if not (1 <= p2 <= 5 and 1 <= i2 <= 5):
            continue
        if categoria_riesgo(puntaje_riesgo(p2, i2)) != categoria_actual:
            return True
    return False


def evaluar_matriz(riesgos: list[dict[str, Any]] = RIESGOS_SIMULADOR) -> list[dict[str, Any]]:
    """Calcula puntaje, categoría y sensibilidad `[AL LIMITE]` para cada riesgo."""
    evaluados = []
    for r in riesgos:
        fila = dict(r)
        fila["puntaje"] = puntaje_riesgo(fila["probabilidad"], fila["impacto"])
        fila["categoria"] = categoria_riesgo(fila["puntaje"])
        fila["al_limite"] = esta_en_el_limite(fila["probabilidad"], fila["impacto"])
        evaluados.append(fila)
    return sorted(evaluados, key=lambda x: -x["puntaje"])


def exportar_markdown(ruta_salida: str | Path = "docs/matriz_riesgos.md") -> str:
    """Genera `docs/matriz_riesgos.md` con tabla completa y revisión de límites."""
    evaluados = evaluar_matriz()
    lineas = [
        "# Matriz de Riesgos — Motor de Simulación Operativa (Geología de Exploración y QA/QC)",
        "",
        "| Categoría | Puntaje | Al límite | Riesgo | Mitigación implementada | Punto de supervisión humana |",
        "| :--- | :---: | :---: | :--- | :--- | :--- |",
    ]
    for r in evaluados:
        marca = "Sí" if r["al_limite"] else "No"
        lineas.append(
            f"| **{r['categoria']}** | {r['puntaje']} ({r['probabilidad']}×{r['impacto']}) | {marca} | "
            f"{r['riesgo']} | {r['mitigacion']} | {r['punto_supervision']} |"
        )
    contenido = "\n".join(lineas) + "\n"
    ruta = Path(ruta_salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(contenido, encoding="utf-8")
    return contenido


if __name__ == "__main__":
    for r in evaluar_matriz():
        marca = " [AL LIMITE]" if r["al_limite"] else ""
        print(f"{r['categoria']:8} ({r['puntaje']:2}) - {r['riesgo']}{marca}")
    exportar_markdown()
    print("\nMatriz exportada a docs/matriz_riesgos.md")
