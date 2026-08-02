from uuid import UUID

from pydantic import BaseModel


class MessageCreate(BaseModel):
    session_id: UUID
    role: str
    content: str


class MessageResponse(BaseModel):
    id: UUID
    session_id: UUID
    role: str
    content: str

    class Config:
        from_attributes = True