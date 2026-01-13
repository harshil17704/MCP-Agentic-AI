from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
from datetime import datetime, timezone
import uuid
from sqlalchemy.dialects.postgresql import UUID

if TYPE_CHECKING:
    from .conversation import Conversation
    from .user import User

from enum import Enum

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"

class Message(SQLModel, table = True):
    __tablename__ = "messages"

    id : int = Field(UUID(as_uuid = True), primary_key = True, default_factory = uuid.uuid4)
    role : MessageRole
    content : str

    conversation_id : int = Field(foreign_key = "conversation.id", ondelete = "CASCADE")
    user_id : int = Field(foreign_key = "user.id", ondelete = "CASCADE")
    created_at : datetime = Field(default_factory =lambda: datetime.now(timezone.utc))
    updated_at : datetime = Field(default_factory = lambda: datetime.now(timezone.utc))

    # Relationships
    conversation : "Conversation" = Relationship(back_populates = "messages", sa_relationship_kwargs = {"foreign_keys" : "[Message.conversation_id]"})
    user : "User" = Relationship(back_populates = "messages", sa_relationship_kwargs = {"foreign_keys" : "[Message.user_id]"})
