import asyncio
import hashlib
import re
import uuid
from pathlib import Path

import chromadb
from chromadb.errors import NotFoundError

from app.config import settings
from app.services.gemini_service import gemini_service


Path(settings.chroma_path).mkdir(parents=True, exist_ok=True)
chroma_client = chromadb.PersistentClient(path=settings.chroma_path)


def _collection_name(tenant_id: str, mode: str) -> str:
    digest = hashlib.sha256(f"{tenant_id}:{mode}".encode("utf-8")).hexdigest()
    return f"rag_{digest[:24]}"


async def clear_collection(tenant_id: str, mode: str) -> None:
    name = _collection_name(tenant_id, mode)
    try:
        await asyncio.to_thread(chroma_client.delete_collection, name=name)
    except NotFoundError:
        return


def chunk_text(
    text: str,
    chunk_size: int | None = None,
    overlap: int | None = None,
) -> list[str]:
    size = chunk_size if chunk_size is not None else settings.chunk_size
    overlap_size = overlap if overlap is not None else settings.chunk_overlap
    if size <= 0:
        raise ValueError("chunk_size must be greater than zero")
    if overlap_size < 0 or overlap_size >= size:
        raise ValueError("chunk_overlap must be non-negative and less than chunk_size")

    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []

    chunks: list[str] = []
    start = 0
    while start < len(normalized):
        end = min(start + size, len(normalized))
        if end < len(normalized):
            boundary = normalized.rfind(" ", start + size // 2, end)
            if boundary > start:
                end = boundary

        chunk = normalized[start:end].strip()
        if chunk:
            chunks.append(chunk)

        next_start = end - overlap_size
        if next_start <= start:
            next_start = end
        start = next_start

    return chunks


async def ingest_document(
    tenant_id: str,
    mode: str,
    filename: str,
    text: str,
) -> int:
    chunks = chunk_text(text)
    if not chunks:
        return 0

    embeddings = await gemini_service.embed_texts(
        chunks,
        task_type="RETRIEVAL_DOCUMENT",
    )
    collection = chroma_client.get_or_create_collection(
        name=_collection_name(tenant_id, mode)
    )

    ids = [str(uuid.uuid4()) for _ in chunks]
    metadatas = [
        {"source": filename, "chunk_index": index}
        for index in range(len(chunks))
    ]

    await asyncio.to_thread(
        collection.add,
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas,
    )
    return len(chunks)


async def retrieve_context(
    tenant_id: str,
    mode: str,
    query: str,
) -> tuple[str, list[str]]:
    collection = chroma_client.get_or_create_collection(
        name=_collection_name(tenant_id, mode)
    )
    count = await asyncio.to_thread(collection.count)
    if count == 0:
        return "", []

    query_embeddings = await gemini_service.embed_texts(
        [query],
        task_type="RETRIEVAL_QUERY",
    )
    results = await asyncio.to_thread(
        collection.query,
        query_embeddings=query_embeddings,
        n_results=min(settings.rag_top_k, count),
    )

    documents = results.get("documents") or []
    metadatas = results.get("metadatas") or []
    docs = documents[0] if documents else []
    metas = metadatas[0] if metadatas else []

    sources = list(
        dict.fromkeys(
            str(metadata.get("source", "unknown"))
            for metadata in metas
            if isinstance(metadata, dict)
        )
    )
    context = "\n\n---\n\n".join(str(document) for document in docs)
    return context, sources
