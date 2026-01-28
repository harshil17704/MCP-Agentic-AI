from datetime import datetime
from uuid import UUID
from sqlmodel import SQLModel


# Create Embeddings

class EmbeddingCreate(SQLModel):
    vector_index: int
    embedding_model: str
    dimension: int


# Update Embeddings

class EmbeddingRebuild(SQLModel):
    vector_index: int
    embedding_model: str
    dimension: int
