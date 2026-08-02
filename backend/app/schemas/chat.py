from typing import Literal
from uuid import UUID
from pydantic import BaseModel


class ChatRequest(BaseModel):
    session_id: UUID
    message: str
    format: Literal[
        "ship30for30",
        "linkedin",
        "markdown",
        "executive_summary",
        "bullet_notes"
    ] | None = None


class SourceCitation(BaseModel):
    document: str
    page: int | None
    chunk: int
    quote: str | None = None
    type: str | None = None
    episode: str | None = None
    title: str | None = None


class ChatResponse(BaseModel):
    reply: str
    sources: list[SourceCitation]
    artifact_markdown: str | None = None
    artifact_html: str | None = None
    artifact_markdown: str | None = None
    artifact_html: str | None = None