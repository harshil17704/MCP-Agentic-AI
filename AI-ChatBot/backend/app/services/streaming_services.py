import asyncio
import json
from backend.app.services.base_services import BaseService
from backend.app.services.messages_services import MessageServices
from uuid import UUID

class StreamingServices(BaseService):
    """Service class created for handling conversation message stream related operations.

    Args:
        BaseService : Base Service class for common functionality
    """
    def __init__(self, session):
        self.session = session
        self.message_services = MessageServices(session)

    def _event(self, event_type, value):
        data = json.dumps({"type": event_type, "value": value})
        return f"data: {data}\n\n"

    async def stream_response(self, conversation_id : UUID, user_id : UUID):
        """This is the function used for getting response from Agent in real-time.

        Args:
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID
        """

        response_text = "This is a real-time smaple streaming response."
        collected = ""

        # Send status
        yield self._event("status", "thinking")

        for word in response_text.split(" "):
            collected += word + " "
            yield self._event("token", word + " ")
            await asyncio.sleep(0.15)


        # Save assistant message
        self.message_services.save_assistant_message(conversation_id, collected, user_id)

        yield self._event("done", None)
