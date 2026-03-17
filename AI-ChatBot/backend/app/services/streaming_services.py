# import asyncio
# import json
# from uuid import UUID
# import logging
# from backend.app.services.base_services import BaseService
# from backend.app.services.messages_services import MessageServices
# from backend.app.services.retrieval_services import RetrievalServices
# from backend.app.services.stm_services import STMManager
# from backend.app.services.conversation_services import ConversationServices
# from backend.app.services.memory_retrieval_services import MemoryRetrievalServices
# from backend.app.schemas.messages import MessageCreate
# from backend.app.models.messages import MessageRole
# from backend.app.core.tokenizer.token_counter import TokenCounter
# from backend.app.core.llm.gemini_client import GeminiClient


# class StreamingServices(BaseService):
#     """
#     Service class for handling real-time streaming responses.
#     """

#     def __init__(self, session):
#         self.session = session
#         self.message_services = MessageServices(session)
#         # self.retrieval_services = RetrievalServices(session)
#         self.stm_services = STMManager(session)
#         self.conversation_services = ConversationServices(session)
#         self.memory_retrieval_services = MemoryRetrievalServices(session)

#         self.gemini_client = GeminiClient()
#         self.token_counter = TokenCounter()

#     def _event(self, event_type, value):
#         data = json.dumps({"type": event_type, "value": value})
#         return f"data: {data}\n\n"

#     async def stream_response(self, conversation_id: UUID, user_id: UUID, user_input: str, parent_message_id : UUID):
#         """
#         Streams assistant response and persists messages correctly.

#         Args:
#             conversation_id (UUID): Conversation ID
#             user_id (UUID): User ID
#             user_input (str): User query/message
#             parent_message_id (UUID): Message ID
#         """
#         stm_messages = await self.stm_services.get_stm_messages(conversation_id = conversation_id, user_id = user_id)

#         conversation = await self.conversation_services.get_conversation_by_id(id = conversation_id, user_id = user_id)

#         conversation_summary = conversation["data"].summary if conversation else None

#         ltm_memories = await self.memory_retrieval_services.retrieve_relevant_memories(user_id = user_id, query_text = user_input)

#         # file_chunks = await self.retrieval_services.retrieve(query = user_input, user_id = user_id, conversation_id = conversation_id)

#         prompt = ""

#         if ltm_memories:
#             prompt += "LONG-TERM MEMORY:\n"
#             for mem in ltm_memories["data"]:
#                 prompt += f"- {mem.content}\n"
#             prompt += "\n"

#         if conversation_summary:
#             prompt += "CONVERSATION SUMMARY:\n"
#             prompt += conversation_summary + "\n\n"

#         if stm_messages:
#             prompt += "RECENT CONVERSATION:\n"
#             for msg in stm_messages:
#                 prompt += f"{msg.role.upper()}: {msg.content}\n"
#             prompt += "\n"

#         # if file_chunks:
#         #     prompt += "REFERENCE DOCUMENTS:\n"
#         #     prompt += self.retrieval_services.build_retrieval_context(file_chunks["data"])
#         #     prompt += "\n"

#         prompt += f"USER QUERY:\n{user_input}"

#         full_response = ""

#         async for chunk in self.gemini_client.stream_response(user_input):
#             full_response += chunk
#             yield self._event("token", chunk)

#         data = MessageCreate(
#                 role=MessageRole.ASSISTANT,
#                 content=full_response,
#                 token_count=self.token_counter.count_tokens(full_response),
#                 parent_message_id=parent_message_id
#             )

#         self.message_services.send_assistant_message(conversation_id, data, user_id)

#         yield self._event("done", None)
import asyncio
import json
from uuid import UUID
import logging

from backend.app.services.base_services import BaseService
from backend.app.services.messages_services import MessageServices
# from backend.app.services.retrieval_services import RetrievalServices
from backend.app.services.stm_services import STMManager
from backend.app.services.conversation_services import ConversationServices
from backend.app.services.memory_retrieval_services import MemoryRetrievalServices

from backend.app.schemas.messages import MessageCreate
from backend.app.models.messages import MessageRole
from backend.app.core.tokenizer.token_counter import TokenCounter
from backend.app.core.llm.gemini_client import GeminiClient


logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.WARNING)


class StreamingServices(BaseService):
    """
    Service class for handling real-time streaming responses.
    """

    def __init__(self, session):
        self.session = session
        self.message_services = MessageServices(session)
        self.stm_services = STMManager(session)
        self.conversation_services = ConversationServices(session)
        self.memory_retrieval_services = MemoryRetrievalServices(session)

        self.gemini_client = GeminiClient()
        self.token_counter = TokenCounter()

    def _event(self, event_type, value):
        data = json.dumps({"type": event_type, "value": value})
        return f"data: {data}\n\n"

    async def stream_response(
        self,
        conversation_id: UUID,
        user_id: UUID,
        user_input: str,
        parent_message_id: UUID,
    ):
        logger.warning(
            "STREAM START → conversation_id=%s user_id=%s",
            conversation_id,
            user_id,
        )

        # STM
        try:
            stm_messages = await self.stm_services.get_stm_messages(
                conversation_id=conversation_id,
                user_id=user_id,
            )
            logger.warning("STM MESSAGES COUNT → %s", len(stm_messages))
        except Exception as e:
            logger.exception("STM FETCH FAILED")
            stm_messages = []

        # Conversation + summary
        try:
            conversation = await self.conversation_services.get_conversation_by_id(
                id=conversation_id,
                user_id=user_id,
            )
            logger.warning("CONVERSATION FETCHED → %s", bool(conversation))
        except Exception:
            logger.exception("CONVERSATION FETCH FAILED")
            conversation = None

        try:
            conversation_summary = (
                conversation["data"].summary if conversation else None
            )
            logger.warning(
                "SUMMARY PRESENT → %s",
                bool(conversation_summary),
            )
        except Exception:
            logger.exception("SUMMARY ACCESS FAILED")
            conversation_summary = None

        # LTM
        try:
            ltm_memories = await self.memory_retrieval_services.retrieve_relevant_memories(
                user_id=user_id,
                query_text=user_input,
            )
            count = len(ltm_memories["data"]) if ltm_memories else 0
            logger.warning("LTM MEMORIES COUNT → %s", count)
        except Exception:
            logger.exception("LTM RETRIEVAL FAILED")
            ltm_memories = None

        # Prompt building
        prompt = ""

        if ltm_memories and ltm_memories.get("data"):
            prompt += "LONG-TERM MEMORY:\n"
            for mem in ltm_memories["data"]:
                prompt += f"- {mem.content}\n"
            prompt += "\n"

        if conversation_summary:
            prompt += "CONVERSATION SUMMARY:\n"
            prompt += conversation_summary + "\n\n"

        if stm_messages:
            prompt += "RECENT CONVERSATION:\n"
            for msg in stm_messages:
                prompt += f"{msg.role.upper()}: {msg.content}\n"
            prompt += "\n"

        prompt += f"USER QUERY:\n{user_input}"

        logger.warning("FINAL PROMPT ↓↓↓\n%s\n↑↑↑ END PROMPT", prompt)

        # Gemini streaming
        full_response = ""

        logger.warning("SENDING PROMPT TO GEMINI")

        async for chunk in self.gemini_client.stream_response(prompt):
            full_response += chunk
            yield self._event("token", chunk)

        logger.warning(
            "STREAM COMPLETE → RESPONSE TOKENS=%s",
            self.token_counter.count_tokens(full_response),
        )

        # Persist assistant message
        try:
            data = MessageCreate(
                role=MessageRole.ASSISTANT,
                content=full_response,
                token_count=self.token_counter.count_tokens(full_response),
                parent_message_id=parent_message_id,
            )

            self.message_services.send_assistant_message(
                conversation_id,
                data,
                user_id,
            )
            logger.warning("ASSISTANT MESSAGE SAVED")
        except Exception:
            logger.exception("FAILED TO SAVE ASSISTANT MESSAGE")

        yield self._event("done", None)
