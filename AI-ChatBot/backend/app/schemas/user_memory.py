from sqlmodel import SQLModel
from typing import Optional
from uuid import UUID
from datetime import datetime
from backend.app.models.user_memory import MemoryType

class UserMemoryCreate(SQLModel):
    content: str
    memory_type : MemoryType
    importance_score: Optional[float] = 0.5
    conversation_id: Optional[UUID] = None


class UserMemoryUpdate(SQLModel):
    content: Optional[str] = None
    memory_type : MemoryType
    importance_score: Optional[float] = None
    is_active: Optional[bool] = None
