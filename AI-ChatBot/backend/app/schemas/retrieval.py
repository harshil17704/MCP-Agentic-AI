from sqlmodel import SQLModel
from uuid import UUID


class RetrievalRequest(SQLModel):
    query: str
    conversation_id: UUID
    top_k: int = 5
