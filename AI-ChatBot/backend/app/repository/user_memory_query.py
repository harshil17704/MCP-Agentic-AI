from typing import List
from uuid import UUID
from sqlmodel import select

from backend.app.repository.base_query import BaseQuery
from backend.app.models.user_memory import UserMemory

class UserMemoryQuery(BaseQuery):
    """Query class used to provide queries for managing conversation memory for long term.

    Args:
        BaseQuery: Base query class for common database operations.
    """
    def __init__(self, session):
        super().__init__(session)

    async def create_memory(self, data, conversation_id : UUID, user_id : UUID) -> UserMemory:
        """This is the fnction used to store the memory.

        Args:
            data : User Memory Payload
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID
        """
        memory = UserMemory(**data.dict(), conversation_id = conversation_id, user_id = user_id)
        return await self.save(memory)

    async def get_by_user(self, user_id: UUID):
        """
        This is the function used to get user specific memory.

        Args:
            user_id (UUID): User ID
        """
        statement = (
            select(UserMemory)
            .where(UserMemory.user_id == user_id)
            .where(UserMemory.is_active == True)
            .order_by(UserMemory.created_at.desc())
        )

        return await self.session.exec(statement).all()

    async def deactivate(self, memory_id: UUID):
        """This is the function used to deactivate

        Args:
            memory_id (UUID): Memory ID
        """
        memory = await self.session.get(UserMemory, memory_id)
        if memory:
            memory.is_active = False
            await self.session.commit()
