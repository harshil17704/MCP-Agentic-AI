from sqlmodel import SQLModel
from datetime import datetime
from typing import List, Optional
from uuid import UUID

# Schema for Messages of Exported Conversation
class ExportedMessage(SQLModel):
    role: str
    content: str
    token_count: int
    parent_message_id: Optional[UUID]
    created_at: datetime

# Schema for Conversation of Exported Conversation
class ExportedConversation(SQLModel):
    title: Optional[str]
    summary: Optional[str]
    last_summarized_message_id: Optional[UUID]
    last_summarized_at: Optional[datetime]
    created_at: datetime

# Schema of Exported Conversation
class ConversationExport(SQLModel):
    version: str
    exported_at: datetime
    conversation: ExportedConversation
    messages: List[ExportedMessage]
