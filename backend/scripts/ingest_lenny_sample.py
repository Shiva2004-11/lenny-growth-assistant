from pathlib import Path
import sys
from itertools import islice

BACKEND_ROOT = Path(__file__).resolve().parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.services.knowledge_base_service import ingest_documents
from app.loaders.transcript_loader import load_transcripts
from app.loaders.index_loader import load_index_documents
from vectorstore.faiss_store import FAISSVectorStore


def main():
    base = Path(__file__).resolve().parent.parent
    candidate = base / "knowledge_base" / "lennys-podcast-transcripts"
    if not candidate.exists():
        candidate = base.parent / "knowledge_base" / "lennys-podcast-transcripts"

    transcripts_path = candidate / "episodes"
    index_path = candidate / "index"

    print("Starting sample ingestion (first 5 episodes + 5 index pages)...")

    vector_db = FAISSVectorStore()
    vector_db.load()

    transcripts = load_transcripts(str(transcripts_path))
    index_docs = load_index_documents(str(index_path))

    small_transcripts = list(islice(transcripts, 5))
    small_index = list(islice(index_docs, 5))

    added = ingest_documents(small_transcripts, vector_db)
    added += ingest_documents(small_index, vector_db)

    print(f"Sample ingestion added {added} chunks")


if __name__ == "__main__":
    main()
