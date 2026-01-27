from backend.app.repository.base_query import BaseQuery
from backend.app.models.messages import Message
from sqlmodel import select
from uuid import UUID
from typing import Optional

class MessageQuery(BaseQuery):
    """
    Query class for handling user-assisant conversation messages.

    Args:
        BaseQuery : Base Query class for common database operations.
    """

    def __init__(self, session):
        super().__init__(session)

    def create_message(self, data, conversation_id : UUID, user_id : UUID) -> Message:
        """This is the function for creating the message.

        Args:
            data : Message Payload
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID

        Returns:
            Message: Message Object
        """
        new_message = Message(**data.dict(), conversation_id = conversation_id, user_id = user_id)
        return self.save(new_message)

    def get_message(self, conversation_id : UUID, user_id : UUID):
        """This is the function for fetching the user-assisant chat.

        Args:
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID
        """

        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id, Message.user_id == user_id)
            .order_by(Message.created_at.asc())
        )
        return self.session.exec(statement).all()
