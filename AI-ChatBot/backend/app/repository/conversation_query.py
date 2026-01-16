from backend.app.repository.base_query import BaseQuery
from backend.app.models.conversation import Conversation
from sqlmodel import select
from uuid import UUID
from typing import Optional

class ConversationQuery(BaseQuery):
    """
    Query class for handling user conversation queries.

    Args:
        BaseQuery : Base query class for common database operations.
    """

    def __init__(self, session):
        super().__init__(session)

    def create_conversation(self, data, user_id: UUID) -> Conversation:
        """
        This is the function for creating a new conversation.

        Args:
            user_id (UUID): The ID of the User.
            title (str): The title of the conversation.

        Returns:
            Conversation: The created Conversation object.
        """
        new_conversation = Conversation(**data.dict(), user_id = user_id)
        return self.save(new_conversation)

    def get_conversations_by_id(self, id : UUID, user_id : UUID):
        """
        This is the fucntion to get the conversation by ID.

        Args:
            id (UUID): Conversaton ID
            user_id (UUID): User ID
        """
        conversation = select(Conversation).where(Conversation.id == id, Conversation.user_id == user_id)
        return self.session.exec(conversation).first()

    def get_conversations(self, user_id: UUID, title: Optional[str] = None):
        """
        This is the function for fetching conversations by title for a specific user.

        Args:
            user_id (UUID): The ID of the User.
            title (str): The title of the conversation.
        """
        statement = select(Conversation).where(Conversation.user_id == user_id)

        if title:
            statement = statement.where(Conversation.title.ilike(f"%{title}%"))

        return self.session.exec(statement).all()


    def update_conversations(self, data, id : UUID, user_id : UUID):
        """
        This is the function for updating the conversation title.

        Args:
            data (dict): Updated Payload
            id (UUID): Conversation ID
            user_id (UUID): User ID
        """
        statement = self.get_conversations_by_id(id, user_id)
        return self.update(statement, data)

    def delete_conversation(self, id: UUID, user_id : UUID):
        """
        This is the function for deleting particular covnersation.
        Args:
            id (UUID): The ID of the Conversation
        """

        conversation = self.get_conversations_by_id(id, user_id)
        return self.delete(conversation)
