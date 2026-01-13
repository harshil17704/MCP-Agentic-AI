from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
from datetime import datetime, timezone
import uuid
from sqlalchemy.dialects.postgresql import UUID

if TYPE_CHECKING:
    from .user import User
    from .messages import Message


class Conversation(SQLModel, table = True):
    __tablename__ = "conversation"

    id : int = Field(UUID(as_uuid = True), primary_key = True, default_factory = uuid.uuid4)
    title : str

    user_id : int = Field(foreign_key = "user.id", ondelete = "CASCADE")

    created_at : datetime = Field(default_factory = lambda: datetime.now(timezone.utc))
    updated_at : datetime = Field(default_factory = lambda: datetime.now(timezone.utc))

    # Relationships
    user : "User" = Relationship(back_populates = "conversations", sa_relationship_kwargs = {"foreign_keys": "[Conversation.user_id]"})
    messages : list["Message"] = Relationship(back_populates = "conversation", sa_relationship_kwargs = {"foreign_keys": "[Message.conversation_id]"})
