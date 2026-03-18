from typing import List, Optional, Dict
from uuid import UUID

from backend.app.services.conversation_services import ConversationServices
from backend.app.services.messages_services import MessageServices
from backend.app.services.user_memory_services import UserMemoryServices

class ContextBuilder:
    """
    Builds structured context from conversation, messages, and memory.
    """
    def __init__(self, session):
        self.session = session
        self.conversation_services = ConversationServices(session)
        self.message_services = MessageServices(session)
        self.user_memory_services = UserMemoryServices(session)

    async def build(self, conversation_id : UUID, user_id : UUID, output_format : str, limit : int = 5):
        """This is the function used for building context to inject it into templates.

        Args:
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID
            output_format (str): Output Format
            limit (int, optional): Limit. Defaults to 5.
        """
        conversation_response = await self.conversation_services.get_conversation_by_id(conversation_id, user_id)
        conversation = conversation_response["data"]

        recent_messages = self.message_services.get_recent_messages(conversation_id, user_id, limit)

        user_memory_response = await self.user_memory_services.get_user_memories(user_id)
        user_memory = user_memory_response["data"]

        memory_text = "\n".join(
            mem.content for mem in user_memory
        ) if user_memory else ""

        return {
            "conversation": {
                "id": str(conversation.id),
                "title": conversation.title,
                "summary": conversation.summary
            },
            "recent_messages": self._format_messages(recent_messages),
            "user_memory": memory_text,
            "output_format": output_format
        }

    @staticmethod
    def _format_messages(messages: List) -> List[Dict[str, str]]:
        """This is the function to provide minimal formatting only.

        Args:
            messages (List): List of Messages
        """
        return [
            {
                "role": msg.role.upper(),
                "content": msg.content
            }
            for msg in messages
        ]
