from sqlmodel import SQLModel
from typing import Optional
from uuid import UUID
from datetime import datetime


class UserMemoryCreate(SQLModel):
    memory_text: str
    importance_score: Optional[float] = 0.5
    conversation_id: Optional[UUID] = None


class UserMemoryUpdate(SQLModel):
    memory_text: Optional[str] = None
    importance_score: Optional[float] = None
    is_active: Optional[bool] = None
