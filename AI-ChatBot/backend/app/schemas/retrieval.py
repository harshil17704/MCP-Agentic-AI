from sqlmodel import SQLModel
from uuid import UUID
from typing import Optional


class RetrievalRequest(SQLModel):
    query: str
    conversation_id: UUID
    top_k: int = 5


class StreamRequest(SQLModel):
    message: str
    parent_message_id: Optional[str] = None
    agent_name: Optional[str] = None
