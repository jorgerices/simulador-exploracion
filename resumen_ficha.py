"""Resumen cuantitativo de la Ficha de Diseño Funcional (Bloque 34)."""

from __future__ import annotations

from ficha_datos import leer_ficha


def main() -> None:
    ficha = leer_ficha()
    impresc = [rf[0] for rf in ficha["rfs"] if rf[1] == "imprescindible"]
    deseables = [rf[0] for rf in ficha["rfs"] if rf[1] == "deseable"]
    fuera = [rf[0] for rf in ficha["rfs"] if rf[1] == "fuera de alcance"]
    rnfs = [r[0] for r in ficha["rnfs"]]

    cubiertos_ca = {ca[1] for ca in ficha["criterios"]}
    sin_criterio = [req for req in (impresc + rnfs) if req not in cubiertos_ca]

    cas_ids = [ca[0] for ca in ficha["criterios"]]
    cas_en_hitos = {ca for h in ficha["hitos"] for ca in h["comprueba"]}
    cas_sueltos = [ca for ca in cas_ids if ca not in cas_en_hitos]
    hitos_sin_ca = [h["id"] for h in ficha["hitos"] if not h["comprueba"]]

    horas_plan = sum(h["horas"] for h in ficha["hitos"])
    horas_posibles = ficha["horas_disponibles"] - ficha["margen_imprevistos"]

    print(f"RF: {len(ficha['rfs'])} | RNF: {len(ficha['rnfs'])}")
    print(f"Alcance: imprescindibles {len(impresc)}, deseables {len(deseables)}, fuera de alcance {len(fuera)}")
    print(f"Criterios de aceptacion: {len(ficha['criterios'])}")
    print(f"Imprescindibles y RNF sin criterio: {', '.join(sin_criterio) if sin_criterio else 'ninguno'}")
    print(
        f"Hitos: {len(ficha['hitos'])} | Horas planificadas: {horas_plan:.1f} h de {horas_posibles:.1f} h posibles "
        f"({ficha['horas_disponibles']:.1f} h menos {ficha['margen_imprevistos']:.1f} h de margen)"
    )
    print(f"Criterios que ningun hito comprueba: {', '.join(cas_sueltos) if cas_sueltos else 'ninguno'}")
    print(f"Hitos sin criterio: {', '.join(hitos_sin_ca) if hitos_sin_ca else 'ninguno'}")


if __name__ == "__main__":
    main()
