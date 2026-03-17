from uuid import UUID
from datetime import datetime, timezone
from typing import Dict

from backend.app.services.base_services import BaseService
from backend.app.services.conversation_services import ConversationServices
from backend.app.services.messages_services import MessageServices
from backend.app.schemas.export_conversation import ConversationExport, ExportedConversation, ExportedMessage


class ExportConversationServices(BaseService):
    """Service Class used to handle conversation export to portable JSON format operation.

    Args:
        BaseService : Base service class for common functionality.
    """

    EXPORT_VERSION = "1.0"

    def __init__(self, session):
        self.session = session
        self.conversation_services = ConversationServices(session)
        self.message_services = MessageServices(session)

    async def export_conversation(self, conversation_id: UUID, user_id: UUID) -> Dict:
        """This is the function used for exporting conversation + messages as JSON.

        Args:
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID

        Returns:
            Dict: JSON Formatted Response
        """

        conversation_response = await self.conversation_services.get_conversation_by_id(id = conversation_id, user_id = user_id)

        conversation = conversation_response["data"]

        messages_response = await self.message_services.get_messages(conversation_id = conversation_id, user_id = user_id)

        messages = messages_response["data"]

        exported_conversation = ExportedConversation(
            title=getattr(conversation, "title", None),
            summary=conversation.summary,
            last_summarized_message_id=(
                conversation.last_summarized_message_id if conversation.last_summarized_message_id else None
            ),
            last_summarized_at=conversation.last_summarized_at,
            created_at=conversation.created_at,
        )

        exported_messages = [
            ExportedMessage(
                role=msg.role,
                content=msg.content,
                token_count=msg.token_count,
                parent_message_id=(
                    msg.parent_message_id if msg.parent_message_id else None
                ),
                created_at=msg.created_at,
            )
            for msg in messages
        ]

        export_payload = ConversationExport(
            version=self.EXPORT_VERSION,
            exported_at=datetime.now(timezone.utc),
            conversation=exported_conversation,
            messages=exported_messages,
        )

        return export_payload.model_dump()
