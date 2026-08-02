from pathlib import Path
from typing import Iterable

from app.services.chunker import chunk_text
from app.ai.embeddings import generate_embeddings
from vectorstore.faiss_store import FAISSVectorStore


def _normalize_text(text: str) -> str:
    return text.replace("\r\n", "\n").strip()


def ingest_documents(documents: Iterable[dict], vector_db: FAISSVectorStore):
    all_embeddings = []
    all_documents = []

    chunk_counter = len(vector_db.documents) + 1

    for document in documents:
        text = _normalize_text(document["text"])

        if not text:
            continue

        chunks = chunk_text(text)

        if not chunks:
            continue

        embeddings = generate_embeddings(chunks)

        for chunk_index, (chunk, embedding) in enumerate(zip(chunks, embeddings), start=1):
            metadata = {
                "text": chunk,
                "source": document["metadata"].get("source"),
                "page": document["metadata"].get("page") or 1,
                "chunk": chunk_counter,
                "document_type": document["metadata"].get("document_type"),
                "episode": document["metadata"].get("episode")
            }

            all_embeddings.append(embedding)
            all_documents.append(metadata)
            chunk_counter += 1

    if all_embeddings:
        vector_db.add(all_embeddings, all_documents)
        vector_db.save()

    return len(all_documents)


def ingest_lenny_transcripts(
    transcripts_path: str,
    index_path: str,
    vector_path: str = "vectorstore"
):
    vector_db = FAISSVectorStore()
    vector_db.load()

    from app.loaders.transcript_loader import load_transcripts
    from app.loaders.index_loader import load_index_documents

    transcript_documents = load_transcripts(transcripts_path)
    index_documents = load_index_documents(index_path)

    total = ingest_documents(transcript_documents, vector_db)
    total += ingest_documents(index_documents, vector_db)

    return total
