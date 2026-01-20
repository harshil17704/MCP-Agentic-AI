from backend.app.services.base_services import BaseService
from backend.app.repository.messages_query import MessageQuery
from backend.app.models.user import User
from backend.app.models.conversation import Conversation
from backend.app.models.messages import Message
from uuid import UUID
from typing import List, Type
from backend.app.models.messages import MessageRole
from backend.app.schemas.messages import AssistantMessageCreate

class MessageServices(BaseService):
    """
    Service class for handling user-assisant chat operations.

    Args:
        BaseService : Base service class for common functionality.
    """
    def __init__(self, session):
        self.session = session
        self.message_queries = MessageQuery(session)

    def send_message(self, id : UUID, data, user : Type[User]):
        """This is the function for creating a new message.

        Args:
            data (dict): Message Payload
            conversation (_type_): Conversation Object
            user (Type[User]): User Object
        """
        message = self.message_queries.create_message(data, id, user.id)


        return self.ok(message = "Message Sent Successfully", data = message)

    def save_assistant_message(self, conversation_id : UUID, content : str, user_id : UUID):
        """This is the function for creating and saving assistant response.

        Args:
            conversation_id (UUID): Conversation ID
            content (str): AI Assistant Reponse
            user_id (UUID): User ID
        """
        assistant_data = AssistantMessageCreate(
            role=MessageRole.ASSISTANT,
            content=content
        )
        return self.message_queries.create_message(
            assistant_data, conversation_id, user_id
        )

    def get_messages(self, conversation_id : UUID, user_id : UUID):
        """This is the function for getting chat history of user-assistant chat.

        Args:
            conversation (Type[Conversation]): Conversation Object
            user (Type[User]): User Object
        """
        messages = self.message_queries.get_message(conversation_id, user_id)
        return self.ok(message = "Chat is Fetched Successfully", data = messages)
