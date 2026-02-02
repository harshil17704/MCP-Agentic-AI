from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
from datetime import datetime, timezone
from uuid import UUID, uuid4

if TYPE_CHECKING:
    from .user import User
    from .conversation import Conversation

class UserMemory(SQLModel):
    __tablename__ = "user_memory"

    id : UUID = Field(default_factory = uuid4, primary_key = True)

    user_id: UUID = Field(foreign_key = "user.id", ondelete = "CASCADE")
    conversation_id: Optional[UUID] = Field(foreign_key = "conversation.id", ondelete = "SET NULL", default = None)

    memory_text: str
    importance_score: float = Field(default=0.5)
    is_active: bool = Field(default=True)

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # # Relationships
    # user: "User" = Relationship(back_populates="memories")
    # conversation: Optional["Conversation"] = Relationship(back_populates = "memories")
