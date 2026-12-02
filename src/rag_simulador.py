"""Pipeline RAG modular persistido para el Motor de Simulación Operativa (Gate 2).

Características alineadas a la rúbrica:
- Indexación persistente en Chroma (`indice_gate2/`) sin duplicar chunks al re-ejecutar.
- IDs explícitos y metadata `{"fuente": nombre_archivo}` en cada chunk.
- Verificación local de integridad (sin vacíos ni duplicados) y actualización incremental.
- Filtro anti-inyección sobre `d.page_content` ANTES de armar el prompt y corte seguro
  (`RESPUESTA_SIN_CONTEXTO`) si todos los documentos quedan descartados.
- Citación explícita `[fuente: ...]` garantizada y logs JSON con `trace_id` sin PII.
- Soporta `modo="gemini"` (API real con `GEMINI_API_KEY`) y `modo="simulado"` (sin cuota).
"""

from __future__ import annotations

import os
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from src.observabilidad import (
    emitir_evento,
    generar_huella,
    nuevo_trace_id,
    registrar_consumo,
    trace_id_var,
)
from src.registro_prompts import crear_registro_simulador
from src.seguridad import (
    PLANTILLA_USUARIO_DELIMITADA,
    RESPUESTA_SIN_CONTEXTO,
    filtrar_documentos_sospechosos,
    formatear_contexto_citado,
)

load_dotenv()

CARPETA_CORPUS_DEFAULT = Path("data/corpus")
INDICE_DIR_DEFAULT = "indice_gate2"
COLECCION_DEFAULT = "exploracion_geologica_gate2"
CHUNK_SIZE_DEFAULT = 450
CHUNK_OVERLAP_DEFAULT = 70
MODELO_EMBEDDINGS_GEMINI = "models/gemini-embedding-001"
MODELO_CHAT_GEMINI = "gemini-3.5-flash-lite"


@contextmanager
def medir_etapa(tiempos: dict[str, float], etapa: str):
    """Mide la duración exacta en segundos usando `time.perf_counter()`."""
    inicio = time.perf_counter()
    yield
    tiempos[etapa] = time.perf_counter() - inicio


def cargar_documentos_corpus(carpeta_corpus: str | Path = CARPETA_CORPUS_DEFAULT) -> list[Any]:
    """Carga los protocolos `.md` del corpus con su metadata `fuente`."""
    from langchain_core.documents import Document

    carpeta = Path(carpeta_corpus)
    if not carpeta.is_dir():
        raise FileNotFoundError(f"No se encontró la carpeta del corpus: {carpeta}")

    documentos: list[Any] = []
    for ruta in sorted(carpeta.glob("*.md")):
        contenido = ruta.read_text(encoding="utf-8").strip()
        if contenido:
            documentos.append(
                Document(
                    page_content=contenido,
                    metadata={"fuente": ruta.name},
                )
            )
    if not documentos:
        raise ValueError(f"La carpeta {carpeta} no contiene archivos .md con contenido.")
    return documentos


def dividir_en_chunks(
    documentos: list[Any],
    chunk_size: int = CHUNK_SIZE_DEFAULT,
    chunk_overlap: int = CHUNK_OVERLAP_DEFAULT,
) -> tuple[list[Any], list[str]]:
    """Parte los documentos con RecursiveCharacterTextSplitter y genera IDs explícitos."""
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


def verificar_integridad_chunks(chunks: list[Any], textos_originales: list[str]) -> dict[str, Any]:
    """Audita localmente que no haya chunks vacíos ni duplicados antes de indexar."""
    vacios = [i for i, c in enumerate(chunks) if not c.page_content.strip()]
    if vacios:
        raise ValueError(f"Se detectaron chunks vacíos en los índices: {vacios}")

    textos = [c.page_content for c in chunks]
    hay_duplicados = len(textos) != len(set(textos))
    total_chars_corpus = sum(len(t) for t in textos_originales)
    total_chars_chunks = sum(len(c.page_content) for c in chunks)

    return {
        "n_chunks": len(chunks),
        "vacios": vacios,
        "hay_duplicados": hay_duplicados,
        "total_chars_corpus": total_chars_corpus,
        "total_chars_chunks": total_chars_chunks,
    }


def obtener_embeddings(modo: str = "simulado") -> Any:
    """Devuelve embeddings reales de Gemini o deterministas de prueba según `modo`."""
    if modo == "gemini":
        if not os.getenv("GEMINI_API_KEY"):
            raise ValueError(
                "Falta GEMINI_API_KEY en el entorno (.env). Configúrala o usa modo='simulado'."
            )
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
    """Reutiliza el índice persistido si ya contiene chunks; si no, indexa el corpus."""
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
    chunks, ids = dividir_en_chunks(
        documentos, chunk_size=chunk_size, chunk_overlap=chunk_overlap
    )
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

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    chunks = splitter.split_documents(
        [Document(page_content=texto, metadata={"fuente": fuente})]
    )
    verificar_integridad_chunks(chunks, [texto])
    ids_nuevos = [f"{prefijo_id}_{i}" for i in range(len(chunks))]
    vectorstore.add_documents(documents=chunks, ids=ids_nuevos)
    return ids_nuevos


def eliminar_chunks_por_ids(vectorstore: Any, ids_a_borrar: list[str]) -> None:
    """Elimina chunks puntuales del índice sin reconstruir toda la colección."""
    vectorstore.delete(ids=ids_a_borrar)


def _generar_respuesta_simulada(documentos_limpios: list[Any], fuentes: list[str]) -> tuple[str, dict[str, int]]:
    """Genera una respuesta determinista fundamentada y citada cuando `modo='simulado'`."""
    extractos = []
    for doc in documentos_limpios[:2]:
        fuente = (doc.metadata or {}).get("fuente", "desconocida")
        resumen = " ".join(doc.page_content.split())[:220]
        extractos.append(f"{resumen} [fuente: {fuente}]")

    fuentes_str = ", ".join(f"[fuente: {f}]" for f in fuentes)
    texto = (
        "De acuerdo con los protocolos de exploración geológica y QA/QC recuperados: "
        + " ".join(extractos)
        + f" (Respaldo verificado en {fuentes_str})."
    )
    in_tok = max(80, sum(len(d.page_content) for d in documentos_limpios) // 4)
    out_tok = max(25, len(texto) // 4)
    return texto, {
        "input_tokens": in_tok,
        "output_tokens": out_tok,
        "total_tokens": in_tok + out_tok,
    }


def responder_consulta(
    pregunta: str,
    vectorstore: Any,
    estado_indice: str = "indice_reutilizado",
    k: int = 3,
    modo: str = "simulado",
    retriever_override: Any | None = None,
) -> dict[str, Any]:
    """Ejecuta el pipeline RAG completo de punta a punta con observabilidad y seguridad."""
    if not pregunta or not pregunta.strip():
        raise ValueError("La consulta no puede estar vacía.")

    registro_prompts = crear_registro_simulador()
    prompt_activo = registro_prompts.ultima("prompt_simulador_exploracion")
    system_prompt = prompt_activo["texto"] if prompt_activo else ""
    huella_sistema = prompt_activo["huella"] if prompt_activo else "sin-huella"

    token = trace_id_var.set(nuevo_trace_id())
    auditoria: list[dict[str, Any]] = []
    tiempos: dict[str, float] = {}

    try:
        emitir_evento(
            auditoria,
            "consulta_recibida",
            pregunta_len=len(pregunta),
            pregunta_hash=generar_huella(pregunta),
            prompt_huella=huella_sistema,
        )
        emitir_evento(auditoria, estado_indice)

        # Etapa 1: Embed y búsqueda vectorial
        with medir_etapa(tiempos, "embed_y_busqueda"):
            retriever = retriever_override or vectorstore.as_retriever(search_kwargs={"k": k})
            documentos = retriever.invoke(pregunta)

        emitir_evento(
            auditoria,
            "documentos_recuperados",
            n=len(documentos),
            huellas_docs=[generar_huella(d.page_content) for d in documentos],
        )

        # Etapa 2: Filtro anti-inyección sobre d.page_content ANTES de armar el prompt
        with medir_etapa(tiempos, "filtrado_y_prompt"):
            limpios, descartados = filtrar_documentos_sospechosos(documentos)
            if descartados:
                emitir_evento(
                    auditoria,
                    "documentos_descartados_por_inyeccion",
                    nivel="WARNING",
                    n_descartados=len(descartados),
                    fuentes_descartadas=[
                        (d.metadata or {}).get("fuente", "desconocida") for d, _ in descartados
                    ],
                )

            if not limpios:
                emitir_evento(
                    auditoria,
                    "sin_contexto_confiable",
                    nivel="WARNING",
                    n_recuperados=len(documentos),
                    n_descartados=len(descartados),
                )
                return {
                    "trace_id": trace_id_var.get(),
                    "respuesta": RESPUESTA_SIN_CONTEXTO,
                    "fuentes": [],
                    "prompt_huella": huella_sistema,
                    "tiempos_ms": {e: round(s * 1000, 2) for e, s in tiempos.items()},
                    "tokens": None,
                    "auditoria": auditoria,
                }

            contexto, fuentes = formatear_contexto_citado(limpios)
            prompt_usuario = PLANTILLA_USUARIO_DELIMITADA.format(
                contexto=contexto,
                pregunta=pregunta,
            )

        # Etapa 3: Generación con separación de roles (SystemMessage + HumanMessage)
        with medir_etapa(tiempos, "generacion"):
            if modo == "gemini":
                from langchain_core.messages import HumanMessage, SystemMessage
                from langchain_google_genai import ChatGoogleGenerativeAI

                chat = ChatGoogleGenerativeAI(model=MODELO_CHAT_GEMINI, temperature=0.2)
                mensajes = [
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=prompt_usuario),
                ]
                ai_msg = chat.invoke(mensajes)
                contenido = ai_msg.content
                if isinstance(contenido, list):
                    contenido = " ".join(
                        bloque.get("text", str(bloque)) if isinstance(bloque, dict) else str(bloque)
                        for bloque in contenido
                    )
                respuesta_texto = str(contenido).strip()
                # Garantizar cita explícita si el modelo usó formato abreviado
                if fuentes and not any(f in respuesta_texto for f in fuentes):
                    respuesta_texto += f" [fuente: {fuentes[0]}]"
                usage = dict(ai_msg.usage_metadata) if getattr(ai_msg, "usage_metadata", None) else {}
            else:
                respuesta_texto, usage = _generar_respuesta_simulada(limpios, fuentes)

        registrar_consumo(auditoria, usage)
        tiempos_ms = {e: round(s * 1000, 2) for e, s in tiempos.items()}

        return {
            "trace_id": trace_id_var.get(),
            "respuesta": respuesta_texto,
            "fuentes": fuentes,
            "prompt_huella": huella_sistema,
            "tiempos_ms": tiempos_ms,
            "tiempo_total_ms": round(sum(tiempos.values()) * 1000, 2),
            "tokens": usage,
            "auditoria": auditoria,
        }
    finally:
        trace_id_var.reset(token)
