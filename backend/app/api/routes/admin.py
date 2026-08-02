from fastapi import APIRouter, HTTPException
from pathlib import Path
import traceback


router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)


@router.post("/ingest-lenny")
def ingest_lenny():
    """Trigger ingestion of the Lenny Podcast transcripts into FAISS/BM25."""
    try:
        # Import ingestion function lazily to avoid heavy model loads at import-time
        from app.services.knowledge_base_service import ingest_lenny_transcripts
        # Resolve repository paths relative to the backend folder
        backend_root = Path(__file__).resolve().parent.parent.parent.parent
        repo_root = backend_root / "knowledge_base" / "lennys-podcast-transcripts"

        transcripts_path = repo_root / "episodes"
        index_path = repo_root / "index"

        if not transcripts_path.exists() or not index_path.exists():
            raise HTTPException(
                status_code=400,
                detail=f"Knowledge base not found at {repo_root}. Ensure knowledge_base/lennys-podcast-transcripts is present."
            )

        print("[admin] Starting Lenny ingestion...")
        print(f"[admin] transcripts: {transcripts_path}")
        print(f"[admin] index: {index_path}")

        added = ingest_lenny_transcripts(
            transcripts_path=str(transcripts_path),
            index_path=str(index_path)
        )

        print(f"[admin] Ingested chunks: {added}")

        return {
            "status": "success",
            "chunks": added
        }

    except HTTPException:
        raise
    except Exception as exc:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(exc))
