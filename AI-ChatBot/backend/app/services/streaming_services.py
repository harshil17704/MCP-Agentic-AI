import asyncio
import json
from uuid import UUID
import logging
from backend.app.services.base_services import BaseService
from backend.app.services.messages_services import MessageServices
from backend.app.services.retrieval_services import RetrievalServices
from backend.app.schemas.messages import MessageCreate
from backend.app.models.messages import MessageRole
from backend.app.core.tokenizer.token_counter import TokenCounter
from backend.app.core.llm.gemini_client import GeminiClient
from backend.app.repository.chunk_query import ChunkQuery
from backend.app.core.embeddings.sentence_transformer_embedding import SentenceTransformerEmbedding
from backend.app.core.vector.store.chroma_store import ChromaVectorStore

class StreamingServices(BaseService):
    """Service class created for handling conversation message stream related operations.

    Args:
        BaseService : Base Service class for common functionality
    """
    def __init__(self, session):
        self.session = session
        self.message_services = MessageServices(session)

        self.gemini_client = GeminiClient()
        self.token_counter = TokenCounter()

    def _event(self, event_type, value):
        data = json.dumps({"type": event_type, "value": value})
        return f"data: {data}\n\n"

    async def stream_response(self, conversation_id: UUID, user_id: UUID, user_input: str, parent_message_id : UUID):
        """
        Streams assistant response and persists messages correctly.

        Args:
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID
            user_input (str): User query/message
        """
        full_response = ""

        async for chunk in self.gemini_client.stream_response(user_input):
            full_response += chunk
            yield self._event("token", chunk)

        data = MessageCreate(
                role=MessageRole.ASSISTANT,
                content=full_response,
                token_count=self.token_counter.count_tokens(full_response),
                parent_message_id=parent_message_id
            )

        self.message_services.send_assistant_message(conversation_id, data, user_id)

        yield self._event("done", None)
