from sqlmodel import SQLModel
from datetime import datetime
from typing import Optional
from uuid import UUID

class ConversationCreate(SQLModel):
    title: str

class ConversationUpdate(SQLModel):
    title: str


class ConversationUpdateSummary(SQLModel):
    summary : Optional[str]
    last_summarized_message_id : Optional[UUID]
    last_summarized_at : Optional[datetime]
