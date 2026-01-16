from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
from datetime import datetime, timezone
from uuid import UUID, uuid4

if TYPE_CHECKING:
    from .user import User
    from .messages import Message


class Conversation(SQLModel, table = True):
    __tablename__ = "conversation"

    id : UUID = Field(default_factory = uuid4, primary_key = True)
    title : str

    user_id : UUID = Field(foreign_key = "user.id", ondelete = "CASCADE")

    created_at : datetime = Field(default_factory = lambda: datetime.now(timezone.utc))
    updated_at : datetime = Field(default_factory = lambda: datetime.now(timezone.utc))

    # Relationships
    user : "User" = Relationship(back_populates = "conversations", sa_relationship_kwargs = {"foreign_keys": "[Conversation.user_id]"})
    messages : list["Message"] = Relationship(back_populates = "conversation", sa_relationship_kwargs = {"foreign_keys": "[Message.conversation_id]"})
