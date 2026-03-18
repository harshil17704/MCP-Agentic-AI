from typing import List, Dict
from uuid import UUID

from backend.app.services.messages_services import MessageServices
from backend.app.services.summarization_services import ConversationSummarizationService
from backend.app.core.tokenizer.token_counter import TokenCounter
from backend.app.core.config import settings


class STMManager:
    """
    Short-Term Memory (STM) Manager

    Responsibilities:
    - Fetch recent messages
    - Trigger summarization if required
    - Apply rolling token window
    """

    def __init__(self, session):
        self.session = session
        self.message_services = MessageServices(session)
        self.summarization_services = ConversationSummarizationService(session)
        self.token_counter = TokenCounter()

    async def get_stm_messages(self, conversation_id: UUID, user_id : UUID) -> List[dict]:
        """This is the function used to get the token safe STM Messages.

        Args:
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID

        Returns:
            List[dict]: List of STM Messages.
        """

        # Fetch last N messages (newest first)
        messages = self.message_services.get_recent_messages(conversation_id = conversation_id, user_id = user_id, limit = settings.STM_MESSAGE_LIMIT)

        if not messages:
            return []

        # Reverse to chronological order
        messages = list(reversed(messages))

        # 2. Check token pressure & summarize if needed
        total_tokens = self.token_counter.count_messages(messages)

        if total_tokens >= settings.MAX_CONTEXT_TOKENS:
            await self.summarization_services.summarize_if_required(conversation_id = conversation_id, user_id = user_id, max_context_tokens = settings.MAX_CONTEXT_TOKENS)

            # Re-fetch messages after summarization
            messages = await self.message_services.get_recent_messages(conversation_id = conversation_id, user_id = user_id, limit = settings.STM_MESSAGE_LIMIT)

            messages = list(reversed(messages))

        # Apply rolling token window
        return self._apply_token_window(messages)

    def _apply_token_window(self, messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Keeps messages within MAX_CONTEXT_TOKENS.
        Drops oldest messages first.
        """

        total_tokens = 0
        selected_messages = []

        for message in reversed(messages):
            message_tokens = self.token_counter.count_message(
                role=getattr(message, "role", ""),
                content=getattr(message, "content", "")
            )

            if total_tokens + message_tokens > settings.MAX_CONTEXT_TOKENS:
                break

            total_tokens += message_tokens
            selected_messages.append(message)

        return list(reversed(selected_messages))
