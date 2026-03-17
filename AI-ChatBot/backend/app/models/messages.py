from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
from datetime import datetime, timezone
from uuid import UUID, uuid4

if TYPE_CHECKING:
    from .conversation import Conversation
    from .user import User
    from .files import Files

from enum import Enum

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class Message(SQLModel, table = True):
    __tablename__ = "messages"

    id : UUID = Field(default_factory = uuid4, primary_key = True)
    role : MessageRole
    content : str
    token_count: int = Field(default=0)

    conversation_id : UUID = Field(foreign_key = "conversation.id", ondelete = "CASCADE")
    user_id : UUID = Field(foreign_key = "user.id", ondelete = "CASCADE")
    parent_message_id: Optional[UUID] = Field(default=None, foreign_key="messages.id", index=True)
    created_at : datetime = Field(default_factory =lambda: datetime.now(timezone.utc))
    updated_at : datetime = Field(default_factory = lambda: datetime.now(timezone.utc))

    # Relationships
    conversation : "Conversation" = Relationship(back_populates = "messages", sa_relationship_kwargs = {"foreign_keys" : "[Message.conversation_id]"})
    user : "User" = Relationship(back_populates = "messages", sa_relationship_kwargs = {"foreign_keys" : "[Message.user_id]"})

    parent: Optional["Message"] = Relationship(
        back_populates="children",
        sa_relationship_kwargs={
            "remote_side": "Message.id",
        },
    )

    children: list["Message"] = Relationship(
        back_populates="parent",
        sa_relationship_kwargs={
            "cascade": "all, delete-orphan",
            "passive_deletes": True,
        },
    )

    files: list["Files"] = Relationship(back_populates="parent_message")
