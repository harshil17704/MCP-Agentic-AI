from typing import Optional
from datetime import datetime
from uuid import UUID
from sqlmodel import SQLModel


# Create Chunk

class FileChunkCreate(SQLModel):
    chunk_index: int
    chunk_text: str
    token_count: int
    page_number: Optional[int] = None
    section_title: Optional[str] = None


# Update Chunk

class FileChunkUpdate(SQLModel):
    chunk_text: Optional[str] = None
    token_count: Optional[int] = None
    page_number: Optional[int] = None
    section_title: Optional[str] = None
