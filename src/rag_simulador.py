"""Pipeline RAG modular persistido — Versión U2.5 (Bloques 24–28).

En esta etapa (Core Bloque 28) el diccionario básico del Bloque 23 se reemplaza
por recuperación semántica sobre los 6 protocolos en `data/corpus/` con Chroma:
- Indexación persistente con IDs explícitos y metadata `{"fuente": archivo.md}`.
- Verificación de integridad de chunks y actualización incremental.
- Prompt dinámico con citación de fuentes y medición de latencia por etapa.

Nota de progresión: en esta unidad todavía NO se incorporan las capas de
observabilidad JSON/trace_id, filtro anti-inyección ni supervisión LangGraph
(que se agregan en la Unidad 2.7 / Core Bloque 32).
"""

from __future__ import annotations

import os
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

load_dotenv()

CARPETA_CORPUS_DEFAULT = Path("data/corpus")
INDICE_DIR_DEFAULT = "indice_gate2"
COLECCION_DEFAULT = "exploracion_geologica_u25"
CHUNK_SIZE_DEFAULT = 450
CHUNK_OVERLAP_DEFAULT = 70
MODELO_EMBEDDINGS_GEMINI = "models/gemini-embedding-001"
MODELO_CHAT_GEMINI = "gemini-3.5-flash-lite"

PROMPT_TEMPLATE = """Responde la pregunta de geología de exploración y QA/QC usando SOLO el contexto de abajo.
Cita la fuente de cada afirmación con su nombre de archivo, por ejemplo [fuente: 03_control_calidad_qaqc_insercion.md].
Si el contexto no alcanza para responder, dilo explícitamente en vez de inventar.

Contexto:
{contexto}

Pregunta: {pregunta}

Respuesta:"""


@contextmanager
def medir_etapa(tiempos: dict[str, float], etapa: str):
    """Cronometra una etapa del flujo RAG usando `time.perf_counter()`."""
    inicio = time.perf_counter()
    yield
    tiempos[etapa] = time.perf_counter() - inicio


def cargar_documentos_corpus(carpeta_corpus: str | Path = CARPETA_CORPUS_DEFAULT) -> list[Any]:
    """Carga los 6 protocolos `.md` del corpus con su metadata `fuente`."""
    from langchain_core.documents import Document

    carpeta = Path(carpeta_corpus)
    if not carpeta.is_dir():
        raise FileNotFoundError(f"No se encontró la carpeta del corpus: {carpeta}")

    documentos: list[Any] = []
    for ruta in sorted(carpeta.glob("*.md")):
        contenido = ruta.read_text(encoding="utf-8").strip()
        if contenido:
            documentos.append(Document(page_content=contenido, metadata={"fuente": ruta.name}))
    if not documentos:
        raise ValueError(f"La carpeta {carpeta} no contiene archivos .md con contenido.")
    return documentos


def verificar_integridad_chunks(chunks: list[Any], textos_originales: list[str]) -> dict[str, Any]:
    """Verifica localmente que no existan chunks vacíos ni duplicados antes de indexar."""
    vacios = [i for i, c in enumerate(chunks) if not c.page_content.strip()]
    if vacios:
        raise ValueError(f"Se detectaron chunks vacíos en los índices: {vacios}")
    textos = [c.page_content for c in chunks]
    return {
        "n_chunks": len(chunks),
        "vacios": vacios,
        "hay_duplicados": len(textos) != len(set(textos)),
        "total_chars_corpus": sum(len(t) for t in textos_originales),
        "total_chars_chunks": sum(len(c.page_content) for c in chunks),
    }


def dividir_en_chunks(
    documentos: list[Any],
    chunk_size: int = CHUNK_SIZE_DEFAULT,
    chunk_overlap: int = CHUNK_OVERLAP_DEFAULT,
) -> tuple[list[Any], list[str]]:
    """Parte los documentos con chunking recursivo y asigna IDs explícitos."""
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    chunks = splitter.split_documents(documentos)
    verificar_integridad_chunks(chunks, [d.page_content for d in documentos])

    contadores: dict[str, int] = {}
    ids: list[str] = []
    for chunk in chunks:
        fuente = (chunk.metadata or {}).get("fuente", "doc")
        base = Path(fuente).stem
        idx = contadores.get(base, 0)
        contadores[base] = idx + 1
        ids.append(f"{base}_c{idx}")
    return chunks, ids


def obtener_embeddings(modo: str = "simulado") -> Any:
    """Devuelve embeddings reales de Gemini o deterministas de prueba."""
    if modo == "gemini":
        if not os.getenv("GEMINI_API_KEY"):
            raise ValueError("Falta GEMINI_API_KEY en .env. Configúrala o usa modo='simulado'.")
        from langchain_google_genai import GoogleGenerativeAIEmbeddings

        return GoogleGenerativeAIEmbeddings(model=MODELO_EMBEDDINGS_GEMINI)

    from langchain_core.embeddings import DeterministicFakeEmbedding

    return DeterministicFakeEmbedding(size=768)


def cargar_o_crear_indice(
    persist_directory: str = INDICE_DIR_DEFAULT,
    collection_name: str = COLECCION_DEFAULT,
    carpeta_corpus: str | Path = CARPETA_CORPUS_DEFAULT,
    modo: str = "simulado",
    chunk_size: int = CHUNK_SIZE_DEFAULT,
    chunk_overlap: int = CHUNK_OVERLAP_DEFAULT,
) -> tuple[Any, str]:
    """Reconecta al índice Chroma persistido o indexa el corpus si está vacío."""
    from langchain_chroma import Chroma

    embeddings = obtener_embeddings(modo=modo)
    persist_abs = os.path.abspath(persist_directory)
    vectorstore = Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        persist_directory=persist_abs,
    )
    if vectorstore.get()["ids"]:
        return vectorstore, "indice_reutilizado"

    documentos = cargar_documentos_corpus(carpeta_corpus)
    chunks, ids = dividir_en_chunks(documentos, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    vectorstore.add_documents(documents=chunks, ids=ids)
    return vectorstore, "indice_creado"


def agregar_protocolo_incremental(
    vectorstore: Any,
    texto: str,
    fuente: str,
    prefijo_id: str,
    chunk_size: int = CHUNK_SIZE_DEFAULT,
    chunk_overlap: int = CHUNK_OVERLAP_DEFAULT,
) -> list[str]:
    """Actualización incremental del índice con IDs explícitos (Bloque 25)."""
    from langchain_core.documents import Document
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks = splitter.split_documents([Document(page_content=texto, metadata={"fuente": fuente})])
    verificar_integridad_chunks(chunks, [texto])
    ids_nuevos = [f"{prefijo_id}_{i}" for i in range(len(chunks))]
    vectorstore.add_documents(documents=chunks, ids=ids_nuevos)
    return ids_nuevos


def formatear_contexto(chunks_recuperados: list[Any]) -> tuple[str, dict[int, str], list[str]]:
    """Arma bloque de contexto numerado, mapa de citas {n: fuente} y lista única de fuentes."""
    lineas: list[str] = []
    citas: dict[int, str] = {}
    fuentes: list[str] = []
    for i, doc in enumerate(chunks_recuperados, start=1):
        fuente = (doc.metadata or {}).get("fuente", "desconocida")
        lineas.append(f"[{i}] [fuente: {fuente}] {doc.page_content}")
        citas[i] = fuente
        if fuente not in fuentes:
            fuentes.append(fuente)
    return "\n\n".join(lineas), citas, fuentes


def responder_consulta(
    pregunta: str,
    vectorstore: Any,
    estado_indice: str = "indice_reutilizado",
    k: int = 3,
    modo: str = "simulado",
    retriever_override: Any | None = None,
) -> dict[str, Any]:
    """Ejecuta el flujo RAG completo (U2.5) midiendo latencia por etapa y tokens."""
    if not pregunta or not pregunta.strip():
        raise ValueError("La consulta no puede estar vacía.")

    tiempos: dict[str, float] = {}
    with medir_etapa(tiempos, "embed_y_busqueda"):
        retriever = retriever_override or vectorstore.as_retriever(search_kwargs={"k": k})
        chunks = retriever.invoke(pregunta)

    with medir_etapa(tiempos, "armado_prompt"):
        contexto, citas, fuentes = formatear_contexto(chunks)
        prompt = PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta)

    with medir_etapa(tiempos, "generacion"):
        if modo == "gemini":
            from langchain_google_genai import ChatGoogleGenerativeAI

            chat = ChatGoogleGenerativeAI(model=MODELO_CHAT_GEMINI, temperature=0.2)
            ai_msg = chat.invoke(prompt)
            contenido = ai_msg.content
            if isinstance(contenido, list):
                contenido = " ".join(
                    b.get("text", str(b)) if isinstance(b, dict) else str(b) for b in contenido
                )
            respuesta_texto = str(contenido).strip()
            if fuentes and not any(f in respuesta_texto for f in fuentes):
                respuesta_texto += f" [fuente: {fuentes[0]}]"
            usage = dict(ai_msg.usage_metadata) if getattr(ai_msg, "usage_metadata", None) else {}
        else:
            extractos = [
                f"{' '.join(d.page_content.split())[:180]} [fuente: {(d.metadata or {}).get('fuente', 'desconocida')}]"
                for d in chunks[:2]
            ]
            respuesta_texto = "Según los protocolos recuperados: " + " ".join(extractos)
            in_tok = max(80, len(prompt) // 4)
            out_tok = max(25, len(respuesta_texto) // 4)
            usage = {"input_tokens": in_tok, "output_tokens": out_tok, "total_tokens": in_tok + out_tok}

    return {
        "estado_indice": estado_indice,
        "respuesta": respuesta_texto,
        "citas": citas,
        "fuentes": fuentes,
        "factor_crecimiento": round(len(prompt) / max(1, len(pregunta)), 1),
        "tiempos_ms": {e: round(s * 1000, 2) for e, s in tiempos.items()},
        "tiempo_total_ms": round(sum(tiempos.values()) * 1000, 2),
        "tokens": usage,
    }
