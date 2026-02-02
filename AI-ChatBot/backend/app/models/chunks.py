from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
from datetime import datetime, timezone
from uuid import UUID, uuid4

if TYPE_CHECKING:
    from .user import User
    from .conversation import Conversation
    from .files import Files
    from .embeddings import Embeddings

class Chunks(SQLModel, table = True):
    __tablename__ = "chunks"

    id : UUID = Field(default_factory = uuid4, primary_key = True)

    user_id : UUID = Field(foreign_key = "user.id", ondelete = "CASCADE")
    conversation_id : UUID = Field(foreign_key = "conversation.id", ondelete = "CASCADE")
    file_id : UUID = Field(foreign_key = "files.id", ondelete = "CASCADE")

    chunk_index : int
    chunk_text : str
    token_count : int
    page_number : Optional[int] = None
    section_title : Optional[str] = None
    created_at : datetime = Field(default_factory = lambda : datetime.now(timezone.utc))

    # Relationships
    user : "User" = Relationship(back_populates = "chunks", sa_relationship_kwargs = {"foreign_keys" : "[Chunks.user_id]"})
    conversation : "Conversation" = Relationship(back_populates = "chunks", sa_relationship_kwargs = {"foreign_keys" : "[Chunks.conversation_id]"})
    files : "Files" = Relationship(back_populates = "chunks", sa_relationship_kwargs = {"foreign_keys" : "[Chunks.file_id]"})
    embeddings : list["Embeddings"] = Relationship(back_populates = "chunks", sa_relationship_kwargs = {"foreign_keys" : "[Embeddings.chunk_id]"})
