from backend.app.services.base_services import BaseService
from backend.app.repository.messages_query import MessageQuery
from backend.app.models.messages import MessageRole
from backend.app.core.tokenizer.token_counter import TokenCounter
from backend.app.schemas.messages import MessageCreate
from uuid import UUID

class MessageServices(BaseService):
    """
    Service class for handling user-assisant chat operations.

    Args:
        BaseService : Base service class for common functionality.
    """
    def __init__(self, session):
        self.session = session
        self.message_queries = MessageQuery(session)
        self.token_counter = TokenCounter()

    def send_message(self, id : UUID, data, user_id : UUID):
        """This is the function for creating a new message.

        Args:
            id: Conversation ID
            data (dict): Message Payload
            user_id (UUID): User ID
        """
        temp = MessageCreate(
            role=MessageRole.USER,
            content=data.content,
            token_count=self.token_counter.count_tokens(data.content),
            parent_message_id=None
        )
        message = self.message_queries.create_message(temp, id, user_id)

        return self.ok(message = "Message Sent Successfully", data = message)

    def send_assistant_message(self, conversation_id : UUID, data, user_id : UUID):
        """This is the function for creating and saving assistant response.

        Args:
            conversation_id (UUID): Conversation ID
            content (str): AI Assistant Reponse
            user_id (UUID): User ID
        """

        message = self.message_queries.create_message(data, conversation_id, user_id)
        return self.ok(message = "Assistant Message Sent Successfully", data = message)

    def get_messages(self, conversation_id : UUID, user_id : UUID):
        """This is the function for getting chat history of user-assistant chat.

        Args:
            conversation (Type[Conversation]): Conversation Object
            user (Type[User]): User Object
        """
        messages = self.message_queries.get_message(conversation_id, user_id)
        return self.ok(message = "Chat is Fetched Successfully", data = messages)

    async def get_recent_messages(self, conversation_id: UUID, user_id : UUID, limit: int):
        """This is the function for fetching last N messages for STM

        Args:
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID
            limit (int): Limit
        """
        return await self.message_queries.fetch_n_messages(
            conversation_id = conversation_id,
            user_id = user_id,
            limit = limit
        )
