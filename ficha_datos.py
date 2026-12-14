"""Parser estructurado de docs/ficha_diseno_funcional.md (Bloque 34)."""

from __future__ import annotations

import re
from pathlib import Path

RUTA_FICHA = Path("docs/ficha_diseno_funcional.md")


def leer_ficha(ruta: Path = RUTA_FICHA) -> dict:
    texto = ruta.read_text(encoding="utf-8")
    secciones = re.findall(r"^##\s+(\d+)\.\s+(.+)$", texto, flags=re.MULTILINE)
    rfs = re.findall(r"^-\s+(RF-\d+)\s*\((imprescindible|deseable|fuera de alcance)\):\s*(.+)$", texto, flags=re.MULTILINE)
    rnfs = re.findall(r"^-\s+(RNF-\d+):\s*(.+)$", texto, flags=re.MULTILINE)
    criterios = re.findall(r"^-\s+(CA-\d+)\s*\((R[NF]+-\d+)\):\s*(.+)$", texto, flags=re.MULTILINE)
    hitos = re.findall(
        r"^-\s+(H\d+)\s*\((\d+(?:\.\d+)?)\s*h\):\s*(.+?)\.\s*Cubre:\s*([^.]+)\.\s*Se comprueba con:\s*([^.]+)\.?$",
        texto,
        flags=re.MULTILINE,
    )
    m_disp = re.search(r"^Horas disponibles:\s*(\d+(?:\.\d+)?)\s*h", texto, flags=re.MULTILINE)
    m_marg = re.search(r"^Margen de imprevistos:\s*(\d+(?:\.\d+)?)\s*h", texto, flags=re.MULTILINE)

    return {
        "texto": texto,
        "secciones": secciones,
        "rfs": rfs,
        "rnfs": rnfs,
        "criterios": criterios,
        "hitos": [
            {
                "id": h[0],
                "horas": float(h[1]),
                "descripcion": h[2].strip(),
                "cubre": [x.strip() for x in h[3].split(",") if x.strip()],
                "comprueba": [x.strip() for x in h[4].split(",") if x.strip()],
            }
            for h in hitos
        ],
        "horas_disponibles": float(m_disp.group(1)) if m_disp else 0.0,
        "margen_imprevistos": float(m_marg.group(1)) if m_marg else 0.0,
    }
