from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
from datetime import datetime, timezone
from uuid import UUID, uuid4
from enum import Enum

if TYPE_CHECKING:
    from .user import User
    from .conversation import Conversation

# Enum Class for Memory Type
class MemoryType(str, Enum):
    preference = "preference"
    fact = "fact"
    summary = "summary"
    correction = "correction"

# Class for User Memory
class UserMemory(SQLModel, table=True):
    __tablename__ = "memories"

    id : UUID = Field(default_factory = uuid4, primary_key = True)

    user_id: UUID = Field(foreign_key = "user.id", index=True, nullable=False, ondelete = "CASCADE")
    conversation_id: Optional[UUID] = Field(default=None, index=True, nullable=True)

    content: str
    memory_type : MemoryType
    importance_score: float = Field(default=0.5)
    is_active: bool = Field(default=True)

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # Relationships
    user: "User" = Relationship(back_populates="memories")
