from sqlalchemy.orm import Session

from app.database.models import Message


def create_message(db: Session, session_id, role, content):

    message = Message(
        session_id=session_id,
        role=role,
        content=content
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    return message


def get_messages(db: Session, session_id):

    return (
        db.query(Message)
        .filter(Message.session_id == session_id)
        .all()
    )