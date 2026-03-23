import logging
from typing import Any, Dict
from uuid import UUID

from backend.app.core.config import settings
from backend.app.core.runtime import AppResources
from backend.app.repository.file_query import FilesQuery
from backend.app.schemas.agent import AgentQueryRequest
from backend.app.services.base_services import BaseService


logger = logging.getLogger(__name__)


class AgentServices(BaseService):
    """
    Service class for handling agent query orchestration.
    """

    def __init__(self, session, resources: AppResources) -> None:
        """
        Initialize Agent service dependencies.

        Args:
            session: Database session.
            resources (AppResources): Shared application resources.
        """
        self.session = session
        self.resources = resources
        self.file_queries = FilesQuery(session)

    def _build_state_key(self, user_id: UUID, context: Dict[str, Any]) -> str:
        """
        Build a stable state key for user/session state management.

        Args:
            user_id (UUID): User ID.
            context (Dict[str, Any]): Request context.

        Returns:
            str: State key.
        """
        session_id = (
            context.get("session_id")
            or context.get("conversation_id")
            or context.get("conversationId")
            or "default"
        )
        return f"{user_id}:{session_id}"

    def _resolve_file_context(self, user_id: UUID, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Resolve file details from context or conversation for file-aware agents.

        Args:
            user_id (UUID): User ID.
            context (Dict[str, Any]): Request context.

        Returns:
            Dict[str, Any]: Enriched context.
        """
        enriched_context = dict(context)

        if enriched_context.get("file_path") and enriched_context.get("file_extension"):
            return enriched_context

        conversation_id = (
            enriched_context.get("conversation_id")
            or enriched_context.get("conversationId")
        )

        if not conversation_id:
            return enriched_context

        try:
            conversation_uuid = UUID(str(conversation_id))
        except Exception:
            return enriched_context

        try:
            files = self.file_queries.get_list_of_files(
                user_id=user_id,
                conversation_id=conversation_uuid,
            )
        except Exception:
            logger.exception("Failed to fetch files for conversation_id=%s", conversation_id)
            return enriched_context

        if not files:
            return enriched_context

        requested_file_id = (enriched_context.get("file_id") or enriched_context.get("fileId"))
        selected_file = None

        if requested_file_id:
            for file in files:
                if str(file.id) == str(requested_file_id):
                    selected_file = file
                    break

        if not selected_file:
            selected_file = sorted(files, key=lambda item: item.uploaded_at)[-1]

        enriched_context.setdefault("file_path", selected_file.storage_path)
        enriched_context.setdefault("file_extension", selected_file.extension)
        enriched_context.setdefault("file_id", str(selected_file.id))
        return enriched_context

    def _validate_payload(self, payload: AgentQueryRequest) -> None:
        """
        Validate payload data.

        Args:
            payload (AgentQueryRequest): Incoming payload.
        """
        if not payload.query.strip():
            self.bad_request(message="Query cannot be empty.")

        if payload.context is None:
            self.bad_request(message="Context must be a valid object.")

        file_extension = payload.context.get("file_extension")
        if file_extension and file_extension.lower() not in settings.ALLOWED_EXTENSIONS:
            self.unprocessable(
                message=f"Unsupported input extension: {file_extension}",
            )

    async def query_agent(
        self,
        payload: AgentQueryRequest,
        user_id: UUID,
    ) -> Dict[str, Any]:
        """
        Route query to best available agent and return response.

        Args:
            payload (AgentQueryRequest): User query payload.
            user_id (UUID): User ID.

        Returns:
            Dict[str, Any]: Standard API response.
        """
        self._validate_payload(payload)

        query_text = payload.query.strip()
        context = self._resolve_file_context(user_id=user_id, context=payload.context)
        context["user_id"] = str(user_id)

        state_key = self._build_state_key(user_id=user_id, context=context)
        self.resources.agent_state_manager.merge_context(state_key, context)

        try:
            result = await self.resources.agent_router.route(
                query=query_text,
                context=context,
            )
        except Exception:
            logger.exception("Agent routing failed for user_id=%s", user_id)
            self.internal_server_error(message="Failed to process agent query.")

        selected_agent = result.get("agent", "general_assistant")
        response_text = result.get("response", "")
        metadata = result.get("metadata", {})

        self.resources.agent_state_manager.set_current_agent(state_key, selected_agent)
        self.resources.agent_state_manager.append_interaction(
            state_key=state_key,
            query=query_text,
            response=response_text,
            agent_name=selected_agent,
            metadata=metadata,
        )

        return self.ok(
            message="Agent query handled successfully",
            data={
                "agent": selected_agent,
                "response": response_text,
                "metadata": metadata,
            },
        )
