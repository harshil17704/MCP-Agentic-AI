from uuid import uuid4, UUID
from typing import Dict

from backend.app.services.base_services import BaseService
from backend.app.services.conversation_services import ConversationServices
from backend.app.services.messages_services import MessageServices
from backend.app.schemas.import_conversation import ConversationImport
from backend.app.schemas.conversations import ConversationCreate, ConversationUpdateSummary
from backend.app.schemas.messages import UserMessageCreate
from backend.app.models.messages import MessageRole


class ImportConversationServices(BaseService):
    """
    Service Class used to handle importing conversations from exported JSON operations.
    """

    SUPPORTED_VERSION = "1.0"

    def __init__(self, session):
        self.session = session
        self.conversation_services = ConversationServices(session)
        self.message_services = MessageServices(session)

    async def import_conversation(self, payload: Dict, user_id : UUID) -> Dict:
        """This is the function used for importing conversation and messages for a user.

        Args:
            payload (Dict): JSON Payload containing Conversation + Messages
            user_id (UUID): User ID

        Returns:
            Dict: _description_
        """
        data = ConversationImport(**payload)

        if data.version != self.SUPPORTED_VERSION:
            return self.unprocessable(message = "Unsupported export version")

        conversation_create = ConversationCreate(
            title=data.conversation.title,
        )

        conversation_response = await self.conversation_services.create_conversation(conversation_create, user_id)

        conversation = conversation_response["data"]
        new_conversation_id = conversation.id

        updated_conversation_summary = ConversationUpdateSummary(
                    summary = data.conversation.summary,
                    last_summarized_message_id = None,
                    last_summarized_at = data.conversation.last_summarized_at
                )
        if data.conversation.summary:
            await self.conversation_services.update_summary(data = updated_conversation_summary, conversation_id = new_conversation_id, user_id = user_id)


        for msg in data.messages:

            message_create = UserMessageCreate(content = msg.content)

            self.message_services.send_message(id = new_conversation_id, data = message_create, user_id = user_id)

        return {
            "conversation_id": new_conversation_id,
            "imported_messages": len(data.messages),
        }
