from backend.app.services.base_services import BaseService
from backend.app.repository.conversation_query import ConversationQuery
from backend.app.models.user import User
from backend.app.models.conversation import Conversation
from uuid import UUID
from typing import List, Type, Optional

class ConversationServices(BaseService):
    """
    Service class for handling conversations-related operations.

    Args:
        BaseService: Base service class for common functionality.
    """

    def __init__(self, session):
        self.session = session
        self.conversation_queries = ConversationQuery(session)

    def create_conversation(self, data, user : Type[User]):
        """
        This is the function for creating conversation.

        Args:
            data (dict): Payload containing title and ID of the conversation.
            user: The user creating the conversation.
        """
        conversation = self.conversation_queries.create_conversation(data, user.id)
        return self.ok(message = "Conversation Created Successfully", data = conversation)

    def get_list_of_conversations(self, user : User, title : Optional[str] = None) -> List[Conversation]:
        """
        This is the function for getting list of conversations.

        Args:
            title (str): Title of any conversation (search filter)
            user : User details (payload)

        Returns:
            List[Conversation]: The list of conversation.
        """
        conversations = self.conversation_queries.get_conversations(user.id, title)
        return self.ok(message = "Conversations Listed Successfully", data = conversations)

    async def get_conversation_by_id(self, id : UUID, user_id : UUID):
        """This is the function for getting the conversation by its ID.

        Args:
            id (UUID): Conversation ID
            user (Type[User]): User Object
        """
        conversation = self.conversation_queries.get_conversations_by_id(id, user_id)
        if not conversation:
            return self.not_found(message = "Conversation Not Found")
        return self.ok(message = "Conversation Fetched Successfully", data = conversation)

    def update_conversation(self, data, conversation_id : UUID, user : User):
        """
        This is the function for updating particular conversation title.

        Args:
            data (dict): Updated Payload
            conversation_id (UUID): Conversation ID
            user (Type[User]): User Payload
        """
        if not self.conversation_queries.get_conversations_by_id(conversation_id, user.id):
            return self.not_found(message = "Conversation Not Found")

        updated_conversation = self.conversation_queries.update_conversations(data, conversation_id, user.id)

        return self.ok(message = "Conversation Updated Successfully", data = updated_conversation)

    def delete_conversation(self, conversation_id : UUID, user : User):
        """
        This is the function for deleting particular conversation.
        Args:
            conversation_id (UUID): Conversation ID
            user (Type[User]): _description_
        """
        if not self.conversation_queries.get_conversations_by_id(conversation_id, user.id):
            return self.not_found(message = "Conversation Not Found")

        self.conversation_queries.delete_conversation(conversation_id, user.id)

        return self.no_content(message = "Conversation Deleted Successfully")

    async def update_summary(self, data, conversation_id : UUID, user_id : UUID):
        """This is the function used to add or update the summary field in conversation table.

        Args:
            data : Update Payload
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID
        """
        if not self.conversation_queries.get_conversations_by_id(conversation_id, user_id):
            return self.not_found(message = "Conversation Not Found")

        updated_conversation = self.conversation_queries.update_conversations(data, conversation_id, user_id)

        return await self.ok(message = "Conversations Listed Successfully", data = updated_conversation)
