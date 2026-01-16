from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
from datetime import datetime, timezone
from uuid import UUID, uuid4

if TYPE_CHECKING:
    from .conversation import Conversation
    from .messages import Message

class User(SQLModel, table = True):
    __tablename__ = "user"

    id : UUID = Field(default_factory = uuid4, primary_key = True)
    username : str = Field(index = True, unique = True)
    email : str = Field(index = True, unique = True)
    password : str

    created_at : datetime = Field(default_factory = lambda: datetime.now(timezone.utc))

    # Relationships
    conversations : list["Conversation"] = Relationship(back_populates = "user", sa_relationship_kwargs = {"foreign_keys": "[Conversation.user_id]"})
    messages : list["Message"] = Relationship(back_populates = "user", sa_relationship_kwargs = {"foreign_keys" : "[Message.user_id]"})
