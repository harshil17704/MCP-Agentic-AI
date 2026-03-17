from typing import List, Optional
from datetime import datetime
from sqlmodel import SQLModel
from uuid import UUID

class ImportedMessage(SQLModel):
    role: str
    content: str
    token_count: int
    parent_message_id: Optional[UUID]
    created_at: datetime


class ImportedConversation(SQLModel):
    title: Optional[str]
    summary: Optional[str]
    last_summarized_message_id: Optional[UUID]
    last_summarized_at: Optional[datetime]
    created_at: datetime


class ConversationImport(SQLModel):
    version: str
    conversation: ImportedConversation
    messages: List[ImportedMessage]
