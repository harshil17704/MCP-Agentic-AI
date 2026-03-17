from typing import List
from uuid import UUID
from sqlmodel import select

from backend.app.repository.base_query import BaseQuery
from backend.app.models.user_memory import UserMemory, MemoryType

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

    async def get_memories_by_user(self, user_id: UUID):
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

        return self.session.exec(statement).all()

    async def get_memories_by_type(self, memory_type : MemoryType, user_id: UUID):
        """
        This is the function used to get memories based on the memory type.

        Args:
            memory_type: Memory Type
            user_id (UUID): User ID
        """
        statement = (
            select(UserMemory)
            .where(UserMemory.user_id == user_id, UserMemory.memory_type == memory_type, UserMemory.is_active == True)
        )

        return self.session.exec(statement).all()

    async def get_memories_by_conversation(self, conversation_id : UUID, user_id : UUID) -> List[UserMemory]:
        """This is the function used to get the conversation specific memories.

        Args:
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID
        """
        statement = (
            select(UserMemory)
            .where(UserMemory.user_id == user_id, UserMemory.conversation_id == conversation_id, UserMemory.is_active == True)
        )

        return self.session.exec(statement).all()


    async def deactivate(self, memory_id: UUID):
        """This is the function used to deactivate

        Args:
            memory_id (UUID): Memory ID
        """
        memory = self.session.get(UserMemory, memory_id)
        if not memory:
            return
        memory.is_active = False
        self.session.add(memory)
        self.session.commit()
