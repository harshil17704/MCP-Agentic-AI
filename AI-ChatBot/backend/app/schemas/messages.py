from sqlmodel import SQLModel, Field
from backend.app.models.messages import MessageRole
from uuid import UUID
from typing import Optional

class MessageCreate(SQLModel):
    role: MessageRole
    content: str
    token_count: int
    parent_message_id: Optional[UUID] = None

class UserMessageCreate(SQLModel):
    content: str
