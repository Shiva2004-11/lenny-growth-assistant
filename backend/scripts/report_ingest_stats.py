from pathlib import Path
import pickle

from vectorstore.faiss_store import FAISSVectorStore
from app.ai.bm25_retriever import BM25Retriever


def main():
    base = Path(__file__).resolve().parent.parent
    kb = base / "knowledge_base" / "lennys-podcast-transcripts"

    episodes_dir = kb / "episodes"
    index_dir = kb / "index"

    episode_count = 0
    if episodes_dir.exists():
        episode_count = sum(1 for p in episodes_dir.iterdir() if p.is_dir())

    index_count = 0
    if index_dir.exists():
        index_count = sum(1 for p in index_dir.glob("*.md"))

    vector_db = FAISSVectorStore()
    vector_db.load()

    doc_count = len(vector_db.documents)
    faiss_count = vector_db.index.ntotal if hasattr(vector_db.index, 'ntotal') else 0

    print(f"Episodes processed     : {episode_count}")
    print(f"Index pages            : {index_count}")
    print(f"Chunks in documents.pkl: {doc_count}")
    print(f"FAISS index ntotal     : {faiss_count}")

    # Build and save BM25 for faster retrieval
    bm25_path = Path("vectorstore/bm25.pkl")

    bm25 = BM25Retriever()
    bm25.build(vector_db.documents)

    with open(bm25_path, "wb") as f:
        pickle.dump(bm25, f)

    print(f"BM25 index saved       : {bm25_path.resolve()}")


if __name__ == "__main__":
    main()
