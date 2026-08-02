from pathlib import Path
import sys
from pathlib import Path as _Path

BACKEND_ROOT = _Path(__file__).resolve().parent.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.services.knowledge_base_service import ingest_lenny_transcripts


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent

    # Support two possible locations for the cloned knowledge base:
    # 1. backend/knowledge_base/...
    # 2. ../knowledge_base/...
    candidate1 = base / "knowledge_base" / "lennys-podcast-transcripts"
    candidate2 = base.parent / "knowledge_base" / "lennys-podcast-transcripts"

    if candidate1.exists():
        repo_root = candidate1
    elif candidate2.exists():
        repo_root = candidate2
    else:
        raise FileNotFoundError(
            f"Transcripts path not found in either {candidate1} or {candidate2}"
        )

    transcripts_path = repo_root / "episodes"
    index_path = repo_root / "index"

    if not transcripts_path.exists():
        raise FileNotFoundError(
            f"Transcripts path not found: {transcripts_path}"
        )

    if not index_path.exists():
        raise FileNotFoundError(
            f"Index path not found: {index_path}"
        )

    print("Starting Lenny knowledge ingestion...")
    print(f"Transcripts path: {transcripts_path}")
    print(f"Index path: {index_path}")

    added = ingest_lenny_transcripts(
        transcripts_path=str(transcripts_path),
        index_path=str(index_path)
    )

    print(f"Ingested {added} chunks into FAISS.")
