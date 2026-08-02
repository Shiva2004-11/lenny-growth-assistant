from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db

from app.schemas.message import (
    MessageCreate,
    MessageResponse
)

from app.services.message_service import (
    create_message,
    get_messages
)

router = APIRouter(
    prefix="/messages",
    tags=["Messages"]
)


@router.post("/", response_model=MessageResponse)
def new_message(
    request: MessageCreate,
    db: Session = Depends(get_db)
):

    return create_message(
        db,
        request.session_id,
        request.role,
        request.content
    )


@router.get("/{session_id}")
def list_messages(
    session_id: UUID,
    db: Session = Depends(get_db)
):

    return get_messages(db, session_id)