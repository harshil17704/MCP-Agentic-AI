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

        # CONFIGURE ASSISTANT RESPONSE
        assistant_reply = f"You said: {data.content}"

        assistant_data = AssistantMessageCreate(
            role=MessageRole.ASSISTANT,
            content=assistant_reply
        )
        assistant_message = self.message_queries.create_message(assistant_data, id, user.id)
        final_message = {
            "User": message,
            "Assistant": assistant_message
        }
        return self.ok(message = "Message Sent Successfully", data = final_message)

    def get_messages(self, conversation_id : UUID, user_id : UUID):
        """This is the function for getting chat history of user-assistant chat.

        Args:
            conversation (Type[Conversation]): Conversation Object
            user (Type[User]): User Object
        """
        messages = self.message_queries.get_message(conversation_id, user_id)
        return self.ok(message = "Chat is Fetched Successfully", data = messages)
