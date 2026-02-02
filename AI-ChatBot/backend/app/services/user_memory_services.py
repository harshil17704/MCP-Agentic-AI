from uuid import UUID

from backend.app.services.base_services import BaseService
from backend.app.repository.user_memory_query import UserMemoryQuery

class UserMemmoryServices(BaseService):
    """Service Class used to handle long term memory of user conversation.

    Args:
        BaseService : Base service class for common functionality.
    """
    def __init__(self, session):
        self.session = session
        self.user_memory_queries = UserMemoryQuery(session)

    async def store_memory(self, data, conversation_id : UUID , user_id : UUID):
        """This is the function used to store the conversation memory.

        Args:
            data (_type_): User Memory Payload
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID
        """
        memory = await self.user_memory_queries.create_memory(data, conversation_id, user_id)

        return self.ok(message = "Memory Stored Successfully", data = memory)

    async def get_user_memories(self, user_id: UUID):
        """This is the function used to fetch user memories.

        Args:
            user_id (UUID): User ID
        """
        memories = await self.repository.get_by_user(user_id)

    async def deactivate_memory(self, memory_id: UUID):
        await self.repository.deactivate(memory_id)
