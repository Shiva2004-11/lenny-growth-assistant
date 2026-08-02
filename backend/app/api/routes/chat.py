from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import (
    chat,
    stream_chat
)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


# ==========================================================
# Normal Chat Endpoint
# ==========================================================

@router.post("/", response_model=ChatResponse)
def chat_api(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    Standard chat endpoint.
    Returns the complete response after generation.
    """

    from app.database.models import ChatSession

    session = (
        db.query(ChatSession)
        .filter(ChatSession.id == request.session_id)
        .first()
    )

    if session is None:
        from fastapi import HTTPException, status

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid session_id: session does not exist. Create a chat session first."
        )

    return chat(
        db,
        request.session_id,
        request.message,
        request.format
    )


# ==========================================================
# Streaming Chat Endpoint
# ==========================================================

@router.post("/stream")
def stream_chat_api(
    request: ChatRequest,
    db: Session = Depends(get_db)
) -> StreamingResponse:
    """
    Streams the LLM response token-by-token.
    """

    return StreamingResponse(
        stream_chat(
            db=db,
            session_id=request.session_id,
            message=request.message
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )