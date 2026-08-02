from pydantic import BaseModel
from uuid import UUID


class SessionCreate(BaseModel):
    title: str = "New Chat"

class SessionUpdate(BaseModel):
    title: str

class SessionPinUpdate(BaseModel):
    is_pinned: bool

class SessionResponse(BaseModel):
    id: UUID
    title: str
    user_id: UUID
    is_pinned: bool = False

    class Config:
        from_attributes = True