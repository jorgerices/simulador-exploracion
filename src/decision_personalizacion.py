"""Decisión fundamentada de estrategia de personalización (Bloque 30 / Gate 2).

Aplica el método de 5 preguntas (RAG vs Fine-tuning completo vs PEFT) al
Motor de Simulación Operativa en Geología de Exploración, Logueo y QA/QC,
ejecuta análisis de sensibilidad y genera `docs/decision_personalizacion.md`.
"""

from __future__ import annotations

from pathlib import Path


RESPUESTAS_SIMULADOR_EXPLORACION: dict[str, bool] = {
    # Los protocolos de terreno, umbrales QA/QC, normativas SERNAGEOMIN y listas de CRM
    # se actualizan por campaña o trimestre -> True (+3 RAG)
    "informacion_cambia_seguido": True,
    # El simulador requiere formato consistente de evaluación y andamiaje de 3 niveles -> True (+2 PEFT, +1 FT)
    "problema_de_formato_o_tono": True,
    # En esta etapa aún no contamos con >= 200 casos etiquetados y auditados -> False
    "dataset_grande_y_de_calidad": False,
    # Presupuesto acotado e iteración rápida de escenarios educativos -> True (+2 RAG, +1 PEFT)
    "presupuesto_limitado_o_iterar_rapido": True,
    # Se proyectan variantes futuras (exploración DDH, muestreo RC, seguridad en faena) -> True (+2 PEFT)
    "necesita_multiples_variantes": True,
}


def recomendar_estrategia(respuestas: dict[str, bool]) -> tuple[dict[str, int], list[str]]:
    """Calcula el puntaje de cada estrategia y reporta empates explícitamente."""
    puntos = {"RAG": 0, "Fine-tuning completo": 0, "PEFT": 0}
    if respuestas["informacion_cambia_seguido"]:
        puntos["RAG"] += 3
    if respuestas["problema_de_formato_o_tono"]:
        puntos["PEFT"] += 2
        puntos["Fine-tuning completo"] += 1
    if respuestas["dataset_grande_y_de_calidad"]:
        puntos["Fine-tuning completo"] += 2
        puntos["PEFT"] += 1
    if respuestas["presupuesto_limitado_o_iterar_rapido"]:
        puntos["RAG"] += 2
        puntos["PEFT"] += 1
    if respuestas["necesita_multiples_variantes"]:
        puntos["PEFT"] += 2

    maximo = max(puntos.values())
    ganadoras = [tecnica for tecnica, p in puntos.items() if p == maximo]
    return puntos, ganadoras


def analisis_sensibilidad(respuestas: dict[str, bool]) -> list[dict[str, object]]:
    """Evalúa cómo cambia la recomendación al invertir una respuesta a la vez."""
    _, base = recomendar_estrategia(respuestas)
    reporte = []
    for clave, valor in respuestas.items():
        variante = dict(respuestas)
        variante[clave] = not valor
        _, ganadoras_v = recomendar_estrategia(variante)
        reporte.append(
            {
                "criterio": clave,
                "nuevo_valor": not valor,
                "ganadoras": ganadoras_v,
                "cambia": set(ganadoras_v) != set(base),
            }
        )
    return reporte


def generar_documento_decision(ruta_salida: str | Path = "docs/decision_personalizacion.md") -> str:
    """Genera el documento completo de decisión fundamentada (4 secciones exigidas)."""
    puntos, ganadoras = recomendar_estrategia(RESPUESTAS_SIMULADOR_EXPLORACION)
    empate = len(ganadoras) > 1
    sensibilidad = analisis_sensibilidad(RESPUESTAS_SIMULADOR_EXPLORACION)

    lineas = [
        "# Decisión de Personalización — Motor de Simulación Operativa (Geología de Exploración y QA/QC)",
        "",
        "## 1. El problema",
        (
            "El motor de simulación operativa para educación superior técnico-profesional y "
            "capacitación en minería debe evaluar decisiones bajo presión en logueo DDH, corte "
            "half-core, control QA/QC y seguridad en alta cordillera, entregando andamiaje "
            "progresivo con respaldo normativo verificable. Un modelo base por sí solo no conoce "
            "los protocolos internos vigentes de cada faena (umbrales de CRM, tasas de blancos, "
            "procedimientos de cadena de custodia) y puede variar el formato de su retroalimentación."
        ),
        "",
        "## 2. Resultado del método de decisión",
    ]
    for tecnica, p in sorted(puntos.items(), key=lambda x: -x[1]):
        lineas.append(f"- **{tecnica}:** {p} puntos")

    if empate:
        lineas.append("")
        lineas.append(f"**Empate detectado entre:** {', '.join(ganadoras)}")

    lineas.extend(
        [
            "",
            "### Análisis de sensibilidad (inversión de un criterio a la vez)",
        ]
    )
    for item in sensibilidad:
        marca = "CAMBIA" if item["cambia"] else "igual"
        lineas.append(
            f"- `{item['criterio']}` -> `{item['nuevo_valor']}`: {item['ganadoras']} [{marca}]"
        )

    lineas.extend(
        [
            "",
            "## 3. Técnica elegida y por qué",
            (
                "**Estrategia elegida: RAG como arquitectura primaria (Gate 2), con PEFT planificado "
                "como complemento opcional en una fase posterior.** Aunque el método arrojó un empate "
                "de 5 puntos entre **RAG** y **PEFT**, el criterio de costo de datos, velocidad de "
                "actualización y trazabilidad inclina la decisión hacia RAG como base indispensable: "
                "los protocolos de exploración, listas de CRM certificados y normas de seguridad cambian "
                "por campaña y exigen citación verificable (`[fuente: ...]`), algo que PEFT no garantiza "
                "por sí solo. El fine-tuning completo (1 punto) se descarta por costo de cómputo y falta "
                "de un dataset masivo etiquetado; el soft-prompting se descarta porque la API gestionada "
                "de Gemini no lo expone."
            ),
            "",
            "## 4. Qué se necesita para ejecutarla (estimación cuantitativa)",
            (
                "- **Para RAG (implementado en Gate 2):** Ya están indexados **6 protocolos técnicos** "
                "(`data/corpus/01..06*.md`) y **12 preguntas de evaluación** etiquetadas antes de correr "
                "el retriever. Para pasar a piloto institucional en educación técnico-profesional, "
                "faltarían **14 protocolos adicionales** (muestreo RC, seguridad en sondaje de aire "
                "reverso, normativa ambiental de lodos y protocolos de laboratorio) para completar un "
                "corpus base de **20 documentos**, con actualización incremental mediante IDs explícitos "
                "(tiempo estimado de curación e indexación: ~6 horas de especialista geológico).\n"
                "- **Para complemento futuro con PEFT (opcional en Gate 3 / producción):** Hoy contamos con "
                "**0 ejemplos etiquetados** en producción; para afinar un adaptador `ADAPTER_SIZE_FOUR` "
                "que estandarice el tono y formato JSON del andamiaje de 3 niveles se necesitarían al menos "
                "**200 ejemplos revisados** (40 por cada tipo de decisión operativa). A 5 minutos por ejemplo "
                "más 20 % de doble revisión (2 min/ejemplo), el etiquetado demanda **18 horas humanas**."
            ),
        ]
    )

    contenido = "\n".join(lineas) + "\n"
    ruta = Path(ruta_salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(contenido, encoding="utf-8")
    return contenido


if __name__ == "__main__":
    puntos, ganadoras = recomendar_estrategia(RESPUESTAS_SIMULADOR_EXPLORACION)
    print("Puntajes:", puntos)
    print("Ganadoras:", ganadoras)
    generar_documento_decision()
    print("Documento generado en docs/decision_personalizacion.md")
