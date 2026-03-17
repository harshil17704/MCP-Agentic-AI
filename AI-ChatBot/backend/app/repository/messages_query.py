from backend.app.repository.base_query import BaseQuery
from backend.app.models.messages import Message
from backend.app.models.files import Files
from sqlmodel import select
from uuid import UUID
from typing import List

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

    def get_replies_for_message(self, parent_message_id : UUID) -> List[Message]:
        """This is the function for fetching replies to particular user message.

        Args:
            parent_message_id (UUID): Parent Message ID

        Returns:
            List[Message]: List of Replies
        """
        statement = (
            select(Message)
            .where(Message.parent_message_id == parent_message_id)
            .order_by(Message.created_at.asc())
        )
        return self.session.exec(statement).all()

    def fetch_n_messages(self, conversation_id : UUID, user_id : UUID, limit : int):
        """This is the function used for fetching last N messages for STM.

        Args:
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID
            limit (int): Limit
        """

        stmt = (
            select(Message)
            .where(Message.conversation_id == conversation_id, Message.user_id == user_id)
            .order_by(Message.created_at.desc())
            .limit(limit=limit)
        )
        return self.session.exec(stmt).all()
