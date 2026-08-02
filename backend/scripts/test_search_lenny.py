from pathlib import Path
import sys

BACKEND_ROOT = Path(__file__).resolve().parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from vectorstore.faiss_store import FAISSVectorStore
from app.ai.embeddings import generate_embeddings


def main():
    vector_db = FAISSVectorStore()
    vector_db.load()

    print(f"Loaded {len(vector_db.documents)} documents in FAISS")

    query = "Lenny on product growth and startups"

    emb = generate_embeddings([query])[0]

    results = vector_db.search(emb, k=5)

    print(f"Top results for query: '{query}'")

    for i, r in enumerate(results, start=1):
        print("---")
        print(i, r.get("episode") or r.get("topic") or r.get("source"))
        print(r.get("title"))
        print(r.get("guest"))
        print(r.get("path"))
        print(r.get("text")[:300].replace('\n', ' '))


if __name__ == "__main__":
    main()
