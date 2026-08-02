from sqlalchemy.orm import Session

from app.ai.summarizer import summarize_conversation
from app.database.models import ConversationSummary
from app.database.models import Message


SUMMARY_AFTER_MESSAGES = 4


def update_summary(db: Session, session_id):
    """
    Generate or update a conversation summary.
    """

    messages = (
        db.query(Message)
        .filter(Message.session_id == session_id)
        .order_by(Message.created_at.asc())
        .all()
    )

    if len(messages) < SUMMARY_AFTER_MESSAGES:
        return

    formatted_messages = []

    for msg in messages:

        formatted_messages.append(
            {
                "role": msg.role,
                "content": msg.content
            }
        )

    summary = summarize_conversation(formatted_messages)

    summary_row = (
        db.query(ConversationSummary)
        .filter(
            ConversationSummary.session_id == session_id
        )
        .first()
    )

    if summary_row:

        summary_row.summary = summary

    else:

        summary_row = ConversationSummary(
            session_id=session_id,
            summary=summary
        )

        db.add(summary_row)

    db.commit()


def get_summary(db: Session, session_id):
    """
    Retrieve conversation summary.
    """

    summary = (
        db.query(ConversationSummary)
        .filter(
            ConversationSummary.session_id == session_id
        )
        .first()
    )

    if summary:
        return summary.summary

    return ""