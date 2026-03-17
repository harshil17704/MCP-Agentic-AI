from datetime import datetime, timezone
from typing import List, Dict, Any
from uuid import UUID

from backend.app.services.conversation_services import ConversationServices
from backend.app.services.messages_services import MessageServices
from backend.app.core.tokenizer.token_counter import TokenCounter
from backend.app.core.llm.hf_summarizer import HuggingFaceSummarizer
from backend.app.core.config import settings
from backend.app.schemas.conversations import ConversationUpdateSummary
from backend.app.services.memory_promotion_services import MemoryPromotionServices
from backend.app.models.messages import Message

class ConversationSummarizationService:
    """
    Handles conversation summarization when context grows too large.
    Uses free HuggingFace models only.
    """

    def __init__(self, session):
        self.session = session
        self.conversation_services = ConversationServices(session)
        self.message_services = MessageServices(session)
        self.memory_promotion_services = MemoryPromotionServices(session)
        self.token_counter = TokenCounter()
        self.summarizer = HuggingFaceSummarizer()

    async def summarize_if_required(self, conversation_id: UUID, user_id : UUID, max_context_tokens: int) -> None:
        """This is the function used for summarizing conversation if token threshold is exceeded.

        Args:
            conversation_id (str): Conversation ID
            max_context_tokens (int): Max Limit
        """

        messages_response = self.message_services.get_messages(conversation_id = conversation_id, user_id = user_id)
        messages = messages_response["data"]
        if not messages:
            return

        total_tokens = self.token_counter.count_messages(messages)

        if total_tokens < max_context_tokens * settings.SUMMARY_TRIGGER_RATIO:
            return

        await self._summarize(conversation_id, user_id, messages)

    async def _summarize(self,conversation_id: UUID, user_id : UUID, messages: List[Message]) -> None:
        """This is the helper function for getting the summary.

        Args:
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID
            messages (List[Dict[str, str]]): List of Messages
        """
        conversation_response = await self.conversation_services.get_conversation_by_id(conversation_id, user_id)
        conversation = conversation_response["data"]
        last_summarized_id = conversation.last_summarized_message_id

        messages_to_summarize = self._get_unsummarized_messages(
            messages, last_summarized_id
        )

        if not messages_to_summarize:
            return

        conversation_text = "\n".join(
            f"{msg.role.upper()}: {msg.content}"
            for msg in messages_to_summarize
        )

        summary = self.summarizer.summarize(conversation_text)

        if conversation.summary:
            summary = f"{conversation.summary}\n{summary}"

        data = ConversationUpdateSummary(
            summary = summary,
            last_summarized_message_id = messages_to_summarize[-1]["id"],
            summarized_at=datetime.now(timezone.utc)
        )

        await self.conversation_services.update_summary(data = data, conversation_id = conversation_id, user_id = user_id)
        await self.memory_promotion_services.promote_from_conversation(
        conversation_id=conversation_id,
        user_id=user_id,
    )

    def _get_unsummarized_messages(self,messages: List[Message],last_summarized_id : UUID) -> List[Message]:
        """This is the function used to retrieve the unsummarized messages.

        Args:
            messages (List[Dict[str,]]): List of Messages
            last_summarized_id (UUID): Message ID that last summarized

        Returns:
            List[Dict[str, str]]: List of Unsummarized messages
        """
        if not last_summarized_id:
            return messages

        for index, msg in enumerate(messages):
            if msg["id"] == last_summarized_id:
                return messages[index + 1 :]

        return messages
