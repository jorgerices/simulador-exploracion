"""Cálculo de presupuesto y horas de construcción del proyecto (Bloque 33/34)."""

HORAS_DISPONIBLES = 24.0
MARGEN_PORCENTAJE = 16.67  # 4 h de margen sobre 24 h
HORAS_MARGEN = 4.0

FUNCIONALIDADES = [
    ("RF-01", "API FastAPI + Pydantic + errores uniformes", 4.0, "imprescindible"),
    ("RF-02", "RAG citado + control de cobertura", 4.0, "imprescindible"),
    ("RF-03", "Motor de simulación DDH-14 + supervisión", 4.0, "imprescindible"),
    ("RF-04", "Seguridad 3 capas + detector alucinaciones", 4.0, "imprescindible"),
    ("RF-05", "Interfaz Streamlit contenerizada", 4.0, "deseable"),
]


def main() -> None:
    total = sum(h for _, _, h, _ in FUNCIONALIDADES)
    tope = HORAS_DISPONIBLES - HORAS_MARGEN
    print(f"Horas disponibles: {HORAS_DISPONIBLES:.1f} h")
    print(f"Margen de imprevistos: {HORAS_MARGEN:.1f} h")
    print(f"Presupuesto planificado: {total:.1f} h de {tope:.1f} h posibles")
    estado = "OK" if total <= tope else "EXCEDIDO"
    print(f"Estado del presupuesto: {estado}")


if __name__ == "__main__":
    main()
