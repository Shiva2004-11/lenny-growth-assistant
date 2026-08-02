import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    String,
    Text,
    ForeignKey,
    DateTime,
    Boolean,
    cast,
)
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB

from app.database.database import Base


# ==========================================================
# User
# ==========================================================

class User(Base):

    __tablename__ = "users"
    __table_args__ = {"schema": "auth"}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    encrypted_password: Mapped[str] = mapped_column(
        "encrypted_password",
        String(255),
        nullable=False
    )

    raw_user_meta_data: Mapped[dict[str, Any] | None] = mapped_column(
        MutableDict.as_mutable(JSONB),
        nullable=True,
    )

    aud: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    role: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    @hybrid_property
    def username(self) -> str | None:
        if not self.raw_user_meta_data:
            return None
        return self.raw_user_meta_data.get("username")

    @username.setter
    def username(self, value: str | None) -> None:
        if self.raw_user_meta_data is None:
            self.raw_user_meta_data = {}
        self.raw_user_meta_data["username"] = value

    @username.expression
    def username(cls):
        return cast(cls.raw_user_meta_data["username"], String)

    @hybrid_property
    def password_hash(self) -> str:
        return self.encrypted_password

    @password_hash.setter
    def password_hash(self, value: str) -> None:
        self.encrypted_password = value

    last_sign_in_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )

    @hybrid_property
    def last_login(self) -> datetime | None:
        return self.last_sign_in_at

    @last_login.setter
    def last_login(self, value: datetime | None) -> None:
        self.last_sign_in_at = value

    @hybrid_property
    def is_active(self) -> bool:
        return self.deleted_at is None

    sessions = relationship(
        "ChatSession",
        back_populates="user",
        cascade="all, delete-orphan"
    )


# ==========================================================
# Chat Session
# ==========================================================

class ChatSession(Base):

    __tablename__ = "chat_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    title: Mapped[str] = mapped_column(
        String(255),
        default="New Chat"
    )

    is_pinned: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("auth.users.id")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    user = relationship(
        "User",
        back_populates="sessions"
    )

    messages = relationship(
        "Message",
        back_populates="session",
        cascade="all, delete-orphan"
    )

    summary = relationship(
        "ConversationSummary",
        back_populates="session",
        uselist=False,
        cascade="all, delete-orphan"
    )


# ==========================================================
# Messages
# ==========================================================

class Message(Base):

    __tablename__ = "messages"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("chat_sessions.id")
    )

    role: Mapped[str] = mapped_column(
        String(20)
    )

    content: Mapped[str] = mapped_column(
        Text
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    session = relationship(
        "ChatSession",
        back_populates="messages"
    )


# ==========================================================
# Conversation Summary
# ==========================================================

class ConversationSummary(Base):

    __tablename__ = "conversation_summaries"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("chat_sessions.id"),
        unique=True
    )

    summary: Mapped[str] = mapped_column(
        Text
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    session = relationship(
        "ChatSession",
        back_populates="summary"
    )