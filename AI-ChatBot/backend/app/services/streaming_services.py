import json
from uuid import UUID
import logging

from backend.app.services.base_services import BaseService
from backend.app.services.messages_services import MessageServices
from backend.app.services.agent_services import AgentServices

from backend.app.schemas.messages import MessageCreate
from backend.app.schemas.agent import AgentQueryRequest
from backend.app.models.messages import MessageRole
from backend.app.core.tokenizer.token_counter import TokenCounter
from backend.app.core.runtime import AppResources


logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.WARNING)


class StreamingServices(BaseService):
    """
    Service class for handling real-time streaming responses.
    """

    def __init__(self, session, resources: AppResources):
        self.session = session
        self.message_services = MessageServices(session)
        self.agent_services = AgentServices(session=session, resources=resources)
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
        forced_agent: str | None = None,
    ):
        logger.warning(
            "STREAM START → conversation_id=%s user_id=%s",
            conversation_id,
            user_id,
        )
        yield self._event(
            "agent_status",
            {
                "active_agent": forced_agent or "general_assistant",
                "status": "processing",
                "steps": ["agent_selected"],
            },
        )

        request_context = {
            "conversation_id": str(conversation_id),
        }
        if forced_agent:
            request_context["agent_name"] = forced_agent

        agent_response = await self.agent_services.query_agent(
            payload=AgentQueryRequest(
                query=user_input,
                context=request_context,
            ),
            user_id=user_id,
        )
        data = agent_response.get("data", {}) if isinstance(agent_response, dict) else {}
        full_response = data.get("response", "") or ""
        agent_status = data.get("agent_status", {})
        metadata = data.get("metadata", {}) or {}

        yield self._event("agent_status", agent_status)

        # Stream by token-like chunks to keep real-time UX while using AgentServices.
        chunks = full_response.split(" ")
        for idx, chunk in enumerate(chunks):
            suffix = " " if idx < len(chunks) - 1 else ""
            yield self._event("token", f"{chunk}{suffix}")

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

        mention_suggestions = metadata.get("mention_suggestions", [])
        yield self._event(
            "done",
            {
                "active_agent": agent_status.get("active_agent"),
                "status": agent_status.get("status", "completed"),
                "steps": agent_status.get("steps", []),
                "agent_suggestions": mention_suggestions if isinstance(mention_suggestions, list) else [],
            },
        )
