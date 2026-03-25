from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
from datetime import datetime, timezone
from uuid import UUID, uuid4
from enum import Enum

if TYPE_CHECKING:
    from .user import User
    from .conversation import Conversation
    from .files import Files


class JobStatusEnum(str, Enum):
    queued = "queued"
    running = "running"
    done = "done"
    failed = "failed"


class FileProcessingJob(SQLModel, table = True):
    __tablename__ = "file_processing_job"

    id : UUID = Field(default_factory = uuid4, primary_key = True)

    user_id : UUID = Field(foreign_key = "user.id", ondelete = "CASCADE")
    conversation_id : UUID = Field(foreign_key = "conversation.id", ondelete = "CASCADE")
    file_id : UUID = Field(foreign_key = "files.id", ondelete = "CASCADE")

    status: JobStatusEnum = Field(default=JobStatusEnum.queued)
    step: str  # parsing, chunking, embedding
    started_at: datetime = Field(default_factory = lambda : datetime.now(timezone.utc))
    ended_at : Optional[datetime] = None

    # Relationship
    user : "User" = Relationship(back_populates = "file_processing_job", sa_relationship_kwargs = {"foreign_keys" : "[FileProcessingJob.user_id]"})
    conversation : "Conversation" = Relationship(back_populates = "file_processing_job", sa_relationship_kwargs = {"foreign_keys" : "[FileProcessingJob.conversation_id]"})
    files : "Files" = Relationship(back_populates = "file_processing_job", sa_relationship_kwargs = {"foreign_keys" : "[FileProcessingJob.file_id]"})
