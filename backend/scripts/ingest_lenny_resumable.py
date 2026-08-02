from pathlib import Path
import sys
import time
import traceback

BACKEND_ROOT = Path(__file__).resolve().parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.loaders.transcript_loader import load_transcripts
from app.loaders.index_loader import load_index_documents
from app.services.knowledge_base_service import ingest_documents
from vectorstore.faiss_store import FAISSVectorStore


def main(batch_sleep: float = 0.1):
    base = Path(__file__).resolve().parent.parent
    kb = base / "knowledge_base" / "lennys-podcast-transcripts"

    transcripts_dir = kb / "episodes"
    index_dir = kb / "index"

    if not transcripts_dir.exists() and not index_dir.exists():
        raise FileNotFoundError(f"Knowledge base not found at {kb}")

    vector_db = FAISSVectorStore()
    vector_db.load()

    episodes = []
    if transcripts_dir.exists():
        episodes = sorted([p for p in transcripts_dir.iterdir() if p.is_dir()])

    index_files = []
    if index_dir.exists():
        index_files = sorted(list(index_dir.glob("*.md")))

    total_episodes = len(episodes)
    total_index = len(index_files)

    print(f"Resumable ingestion starting. Episodes: {total_episodes}, Index pages: {total_index}")

    processed = 0

    # Process episodes one-by-one
    for ep_dir in episodes:
        try:
            doc_iter = load_transcripts(str(ep_dir.parent))

            # Find the specific document for this episode
            docs = [d for d in doc_iter if d["metadata"].get("episode") == ep_dir.name]

            if not docs:
                print(f"Skipping {ep_dir.name}: no transcript found")
                continue

            start = time.time()
            added = ingest_documents(docs, vector_db)
            elapsed = time.time() - start

            print(f"Processed episode {ep_dir.name} (+{added} chunks) in {elapsed:.1f}s")
            processed += 1

            # small sleep to yield
            time.sleep(batch_sleep)

        except Exception:
            traceback.print_exc()
            continue

    # Process index pages
    for idx_file in index_files:
        try:
            docs = list(load_index_documents(str(index_dir)))
            # ingest all index docs in one pass
            start = time.time()
            added = ingest_documents(docs, vector_db)
            elapsed = time.time() - start
            print(f"Processed index pages (+{added} chunks) in {elapsed:.1f}s")
            break
        except Exception:
            traceback.print_exc()
            continue

    print("Resumable ingestion completed.")


if __name__ == "__main__":
    main()
