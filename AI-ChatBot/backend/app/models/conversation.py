from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
from datetime import datetime, timezone
from uuid import UUID, uuid4

if TYPE_CHECKING:
    from .user import User
    from .messages import Message
    from .files import Files
    from .chunks import Chunks
    from .embeddings import Embeddings
    from .file_processing_job import FileProcessingJob
    from .user_memory import UserMemory


class Conversation(SQLModel, table = True):
    __tablename__ = "conversation"

    id : UUID = Field(default_factory = uuid4, primary_key = True)
    title : str

    user_id : UUID = Field(foreign_key = "user.id", ondelete = "CASCADE")

    summary: Optional[str] = Field(default=None)
    last_summarized_message_id: Optional[UUID] = Field(default=None)
    last_summarized_at: Optional[datetime] = Field(default=None)

    created_at : datetime = Field(default_factory = lambda: datetime.now(timezone.utc))
    updated_at : datetime = Field(default_factory = lambda: datetime.now(timezone.utc))

    # Relationships
    user : "User" = Relationship(back_populates = "conversations", sa_relationship_kwargs = {"foreign_keys": "[Conversation.user_id]"})
    messages : list["Message"] = Relationship(back_populates = "conversation", sa_relationship_kwargs = {"cascade": "all, delete-orphan","foreign_keys": "[Message.conversation_id]"})
    files : list["Files"] = Relationship(back_populates = "conversation", sa_relationship_kwargs = {"cascade": "all, delete-orphan","foreign_keys" : "[Files.conversation_id]"})
    chunks : list["Chunks"] = Relationship(back_populates = "conversation", sa_relationship_kwargs = {"cascade": "all, delete-orphan","foreign_keys" : "[Chunks.conversation_id]"})
    embeddings : list["Embeddings"] = Relationship(back_populates = "conversation", sa_relationship_kwargs = {"cascade": "all, delete-orphan","foreign_keys" : "[Embeddings.conversation_id]"})
    file_processing_job : list["FileProcessingJob"] = Relationship(back_populates = "conversation", sa_relationship_kwargs = {"cascade": "all, delete-orphan","foreign_keys" : "[FileProcessingJob.conversation_id]"})
    # memories : list["UserMemory"] = Relationship(back_populates = "conversation")
