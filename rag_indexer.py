"""Indexador idempotente del corpus propio y búsqueda de prueba con chunks recuperados (R6).

Uso:
    python rag_indexer.py --indexar
    python rag_indexer.py --buscar "tasa minima insercion blancos duplicados QA/QC"
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

from servicio.logica import CARPETA_CORPUS, cargar_documentos_corpus, recuperar_chunks_locales

RUTA_INDICE_LOCAL = Path("indice_gate2/indice_chunks.json")


def segmentar_documento(fuente: str, texto: str, chunk_size: int = 700, overlap: int = 100) -> list[dict]:
    """Divide un documento en chunks con ID determinista basado en contenido (evita duplicados)."""
    texto_limpio = re.sub(r"\n{3,}", "\n\n", texto.strip())
    chunks = []
    inicio = 0
    idx = 0
    paso = max(1, chunk_size - overlap)
    while inicio < len(texto_limpio):
        fragmento = texto_limpio[inicio : inicio + chunk_size].strip()
        if fragmento:
            digest = hashlib.sha256(f"{fuente}::{idx}::{fragmento}".encode("utf-8")).hexdigest()[:16]
            chunks.append(
                {
                    "id": f"{fuente}_{idx}_{digest}",
                    "fuente": fuente,
                    "indice": idx,
                    "texto": fragmento,
                }
            )
            idx += 1
        inicio += paso
    return chunks


def indexar_corpus(
    carpeta_corpus: Path = CARPETA_CORPUS,
    ruta_indice: Path = RUTA_INDICE_LOCAL,
    chunk_size: int = 700,
    overlap: int = 100,
) -> dict:
    """Indexa el corpus propio sin duplicar chunks al re-ejecutarse (idempotente)."""
    docs = cargar_documentos_corpus(carpeta_corpus)
    if len(docs) < 3:
        raise ValueError(f"Se requieren al menos 3 documentos en el corpus (hay {len(docs)}).")

    existentes: dict[str, dict] = {}
    if ruta_indice.exists():
        for item in json.loads(ruta_indice.read_text(encoding="utf-8")):
            existentes[item["id"]] = item

    nuevos = 0
    for doc in docs:
        for ch in segmentar_documento(doc["fuente"], doc["contenido"], chunk_size=chunk_size, overlap=overlap):
            if ch["id"] not in existentes:
                existentes[ch["id"]] = ch
                nuevos += 1

    ruta_indice.parent.mkdir(parents=True, exist_ok=True)
    lista_ordenada = sorted(existentes.values(), key=lambda x: (x["fuente"], x["indice"]))
    ruta_indice.write_text(json.dumps(lista_ordenada, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "documentos": len(docs),
        "chunks_totales": len(lista_ordenada),
        "chunks_nuevos": nuevos,
        "ruta_indice": str(ruta_indice),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Indexador RAG idempotente y búsqueda de prueba (R6).")
    parser.add_argument("--indexar", action="store_true", help="Indexa data/corpus/ sin duplicar chunks.")
    parser.add_argument("--buscar", type=str, default="", help="Ejecuta una búsqueda de prueba y muestra chunks.")
    parser.add_argument("--k", type=int, default=3, help="Cantidad de chunks a mostrar.")
    args = parser.parse_args()

    if args.indexar or not args.buscar:
        res = indexar_corpus()
        print(
            f"Indexación idempotente completada: {res['documentos']} docs, "
            f"{res['chunks_totales']} chunks totales ({res['chunks_nuevos']} nuevos)."
        )

    if args.buscar:
        chunks = recuperar_chunks_locales(args.buscar, k=args.k)
        print(f"\nBúsqueda: {args.buscar!r} -> {len(chunks)} chunks recuperados:")
        for i, ch in enumerate(chunks, start=1):
            resumen = ch["texto"].replace("\n", " ")[:180]
            print(f"  [{i}] ({ch['fuente']}, score={ch['score']}): {resumen}...")


if __name__ == "__main__":
    main()
