import json
from uuid import UUID
from backend.app.services.base_services import BaseService
from backend.app.services.conversation_services import ConversationServices
from backend.app.services.user_memory_services import UserMemoryServices
from backend.app.services.memory_retrieval_services import MemoryRetrievalServices
from backend.app.models.user_memory import MemoryType
from backend.app.core.prompts.memory_extraction_prompt import build_memory_extraction_prompt
from backend.app.core.llm.hf_summarizer import HuggingFaceSummarizer
from backend.app.schemas.user_memory import UserMemoryCreate

class MemoryPromotionServices(BaseService):
    """Service class used for handling automated promotion of importtant conversation knowledge into LTM.

    Args:
        BaseService: Base service class for common functionality.
    """
    def __init__(self, session):
        self.session = session
        self.conversation_services = ConversationServices(session)
        self.user_memory_services = UserMemoryServices(session)
        self.memory_retrieval_services = MemoryRetrievalServices(session)
        self.llm = HuggingFaceSummarizer()

    async def promote_from_conversation(self, conversation_id : UUID, user_id : UUID):
        """This is the function used for extracting memories from conversation summary and stores them in LTM

        Args:
            conversation_id (UUID): _description_
            user_id (UUID): _description_
        """
        conversation_response = await self.conversation_services.get_conversation_by_id(id = conversation_id, user_id = user_id)
        conversation = conversation_response["data"]
        if not conversation or not conversation.summary:
            return

        prompt = build_memory_extraction_prompt(conversation.summary)

        raw_response = self.llm.summarize(prompt)

        try:
            extracted_memories = json.loads(raw_response)
        except Exception:
            return

        if not isinstance(extracted_memories, list):
            return

        for item in extracted_memories:
            memory_type = item.get("memory_type")
            content = item.get("content")

            if not memory_type or not content:
                continue

            if memory_type not in MemoryType.__members__:
                continue

            if self._memory_exists(user_id, content):
                continue

            data = UserMemoryCreate(
                content = content.strip(),
                memory_type=MemoryType[memory_type]
            )

            memory = self.user_memory_services.store_memory(data = data, conversation_id = conversation_id, user_id = user_id)

            self.memory_retrieval_services.index_memory(memory)

    def _memory_exists(self, user_id: UUID, content: str) -> bool:
        """
        This is the function that is used to prevent duplicate memories.

        Args:
            user_id (UUID): User ID
            content (str): Memory Content
        """
        memories_response = self.user_memory_services.get_user_memories(user_id)
        memories = memories_response["data"]
        return any(
            content.lower() == m.content.lower()
            for m in memories
        )
