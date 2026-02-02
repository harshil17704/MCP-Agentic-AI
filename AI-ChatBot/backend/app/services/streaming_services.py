import asyncio
import json
from uuid import UUID

from backend.app.services.base_services import BaseService
from backend.app.services.messages_services import MessageServices
from backend.app.schemas.messages import MessageCreate
from backend.app.models.messages import MessageRole
from backend.app.core.tokenizer.token_counter import TokenCounter

class StreamingServices(BaseService):
    """
    Service class for handling real-time streaming responses.
    """

    def __init__(self, session):
        self.session = session
        self.message_services = MessageServices(session)

    def _event(self, event_type, value):
        data = json.dumps({"type": event_type, "value": value})
        return f"data: {data}\n\n"

    async def stream_response(self, conversation_id: UUID, user_id: UUID, user_input: str):
        """
        Streams assistant response and persists messages correctly.

        Args:
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID
            user_input (str): User query/message
        """
        payload = MessageCreate(
                role=MessageRole.USER,
                content=user_input,
                token_count=TokenCounter.count_tokens(user_input),
                parent_message_id=None
            )

        user_message = self.message_services.send_message(conversation_id, payload, user_id)

        yield self._event("status", "thinking")

        response_text = "This is a real-time sample streaming response."
        collected_response = ""

        for word in response_text.split(" "):
            collected_response += word + " "
            yield self._event("token", word + " ")
            await asyncio.sleep(0.15)

        data = MessageCreate(
                role=MessageRole.ASSISTANT,
                content=collected_response.strip(),
                token_count=TokenCounter.count_tokens(collected_response),
                parent_message_id=user_message.id
            )
        self.message_services.send_message(conversation_id, data, user_id)

        yield self._event("done", None)
