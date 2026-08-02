from sqlalchemy.orm import Session

from app.database.models import ChatSession


def create_session(db: Session, user_id, title: str = "New Chat"):

    session = ChatSession(
        user_id=user_id,
        title=title
    )

    db.add(session)

    db.commit()

    db.refresh(session)

    return session


def get_sessions(db: Session):

    return db.query(ChatSession).all()