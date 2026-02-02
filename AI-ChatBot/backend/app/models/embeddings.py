from sqlmodel import SQLModel, Field, Relationship
from typing import TYPE_CHECKING
from datetime import datetime, timezone
from uuid import UUID, uuid4

if TYPE_CHECKING:
    from .user import User
    from .conversation import Conversation
    from .files import Files
    from .chunks import Chunks

class Embeddings(SQLModel, table = True):
    __tablename__ = "embeddings"

    id : UUID = Field(default_factory = uuid4, primary_key = True)

    user_id : UUID = Field(foreign_key = "user.id", ondelete = "CASCADE")
    conversation_id : UUID = Field(foreign_key = "conversation.id", ondelete = "CASCADE")
    file_id : UUID = Field(foreign_key = "files.id", ondelete = "CASCADE")
    chunk_id : UUID = Field(foreign_key = "chunks.id", ondelete = "CASCADE")

    vector_index : int
    embedding_model : str
    dimension : int
    created_at : datetime = Field(default_factory = lambda : datetime.now(timezone.utc))

    # Relationship
    user : "User" = Relationship(back_populates = "embeddings", sa_relationship_kwargs = {"foreign_keys" : "[Embeddings.user_id]"})
    conversation : "Conversation" = Relationship(back_populates = "embeddings", sa_relationship_kwargs = {"foreign_keys" : "[Embeddings.conversation_id]"})
    files : "Files" = Relationship(back_populates = "embeddings", sa_relationship_kwargs = {"foreign_keys" : "[Embeddings.file_id]"})
    chunks : "Chunks" = Relationship(back_populates = "embeddings", sa_relationship_kwargs = {"foreign_keys" : "[Embeddings.chunk_id]"})
