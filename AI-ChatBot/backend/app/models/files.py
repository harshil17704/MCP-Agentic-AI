from sqlmodel import SQLModel, Field, Relationship
from typing import Any, Optional, TYPE_CHECKING
from datetime import datetime, timezone
from uuid import UUID, uuid4
from enum import Enum

if TYPE_CHECKING:
    from .user import User
    from .conversation import Conversation
    from .chunks import Chunks
    from .embeddings import Embeddings
    from .file_processing_job import FileProcessingJob
    from .messages import Message


class FileStatusEnum(str, Enum):
    uploaded = "uploaded"
    processing = "processing"
    ready = "ready"
    failed = "failed"
    generated = "generated"


class Files(SQLModel, table = True):
    __tablename__ = "files"

    id : UUID = Field(default_factory = uuid4, primary_key = True)

    user_id : UUID = Field(foreign_key = "user.id", ondelete = "CASCADE")
    conversation_id : UUID = Field(foreign_key = "conversation.id", ondelete = "CASCADE")
    parent_message_id: UUID | None = Field(foreign_key="messages.id", nullable=True)
    filename : str
    stored_filename : str
    extension : str
    mime_type : str
    size : float
    storage_path : str
    status : FileStatusEnum = Field(default=FileStatusEnum.uploaded)
    checksum : str
    num_chunks : int
    uploaded_at : datetime = Field(default_factory = lambda : datetime.now(timezone.utc))
    processed_at : datetime = Field(default_factory = lambda : datetime.now(timezone.utc))

    # Relationship
    user : "User" = Relationship(back_populates = "files", sa_relationship_kwargs = {"foreign_keys" : "[Files.user_id]"})
    conversation: "Conversation" = Relationship(back_populates = "files", sa_relationship_kwargs = {"foreign_keys" : "[Files.conversation_id]"})
    chunks : list["Chunks"] = Relationship(back_populates = "files", sa_relationship_kwargs = {"cascade": "all, delete-orphan","foreign_keys" : "[Chunks.file_id]"})
    embeddings : list["Embeddings"] = Relationship(back_populates = "files", sa_relationship_kwargs = {"cascade": "all, delete-orphan","foreign_keys" : "[Embeddings.file_id]"})
    file_processing_job : list["FileProcessingJob"] = Relationship(back_populates = "files", sa_relationship_kwargs = {"cascade": "all, delete-orphan","foreign_keys" : "[FileProcessingJob.file_id]"})
    parent_message: Optional["Message"] = Relationship(back_populates="files")
