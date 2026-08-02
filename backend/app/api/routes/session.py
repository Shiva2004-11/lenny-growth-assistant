from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.session import SessionCreate, SessionUpdate
from app.services.session_service import (
    create_session,
    get_sessions
)

from app.core.security import get_current_user
from app.database.models import User
from app.ai.llm import ask_llm

router = APIRouter(
    prefix="/sessions",
    tags=["Sessions"]
)


@router.post("/")
def new_session(
    request: SessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return create_session(db, current_user.id, request.title)


@router.get("/")
def list_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Fix session_service to filter by user_id
    from app.database.models import ChatSession
    return db.query(ChatSession).filter(ChatSession.user_id == current_user.id).all()

@router.delete("/{session_id}")
def delete_session_endpoint(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from app.database.models import ChatSession
    session = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id).first()
    if session:
        db.delete(session)
        db.commit()
    return {"message": "Deleted"}

@router.post("/{session_id}/summarize")
def summarize_session_endpoint(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from app.services.summary_service import update_conversation_summary
    update_conversation_summary(db, session_id)
    # just return success
    return {"message": "Summarized"}


@router.patch("/{session_id}/pin")
def pin_session(
    session_id: str,
    request: __import__('app.schemas.session', fromlist=['SessionPinUpdate']).SessionPinUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from app.database.models import ChatSession
    session = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id).first()
    if session:
        session.is_pinned = request.is_pinned
        db.commit()
        return {"message": "Updated", "is_pinned": session.is_pinned}
    
    from fastapi import HTTPException
    raise HTTPException(status_code=404, detail="Session not found")


@router.put("/{session_id}")
def update_session_title(
    session_id: str,
    request: SessionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from app.database.models import ChatSession
    session = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id).first()
    if session:
        session.title = request.title
        db.commit()
        return {"message": "Updated", "title": session.title}
    
    from fastapi import HTTPException
    raise HTTPException(status_code=404, detail="Session not found")


@router.post("/{session_id}/auto-title")
def auto_title_session(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    from app.database.models import ChatSession, Message
    session = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == current_user.id).first()
    if not session:
        return {"title": "New Chat"}
    
    first_msg = db.query(Message).filter(Message.session_id == session_id, Message.role == "user").order_by(Message.created_at.asc()).first()
    if not first_msg:
        return {"title": "New Chat"}
    
    prompt = f"Generate a short 2-4 word title for a chat session starting with this message: '{first_msg.content}'. Return ONLY the title text, without any quotes."
    
    try:
        title = ask_llm([{"role": "user", "content": prompt}]).strip('"\' ')
        session.title = title
        db.commit()
    except Exception:
        title = "New Chat"
    
    return {"title": session.title}