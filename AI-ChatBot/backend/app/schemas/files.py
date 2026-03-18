from typing import Optional
from datetime import datetime
from uuid import UUID
from sqlmodel import SQLModel
from backend.app.models.files import FileStatusEnum


# Create File

class FileCreate(SQLModel):
    filename: str
    stored_filename: str
    extension: str
    mime_type: str
    size: int
    storage_path: str
    checksum: str
    status : Optional[FileStatusEnum] = None
    num_chunks : Optional[int] = None
    processed_at : Optional[datetime] = None
    parent_message_id: Optional[UUID] = None

# Update File

# class FileRenameUpdate(SQLModel):
#     filename: str


class FileStatusUpdate(SQLModel):
    status: FileStatusEnum


class FileChunkCountUpdate(SQLModel):
    num_chunks: int


class FileProcessedAtUpdate(SQLModel):
    processed_at: datetime

