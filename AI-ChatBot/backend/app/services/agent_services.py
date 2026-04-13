import logging
from time import perf_counter
from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID

from backend.app.core.config import settings
from backend.app.core.runtime import AppResources
from backend.app.repository.chunk_query import ChunkQuery
from backend.app.repository.file_query import FilesQuery
from backend.app.schemas.agent import (
    AgentQueryRequest,
    AgentStatus,
    RootAgentDecision,
)
from backend.app.services.agent_mention_services import AgentMentionService
from backend.app.services.base_services import BaseService
from backend.app.services.memory_retrieval_services import MemoryRetrievalServices
from backend.app.services.retrieval_services import RetrievalServices
from backend.app.services.root_agent_services import RootAgentService
from backend.app.services.stm_services import STMManager


logger = logging.getLogger(__name__)


class AgentServices(BaseService):
    """
    Service class for handling root selection, agent switching, and execution.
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
        self.root_agent_services = RootAgentService()
        self.mention_services = AgentMentionService()
        self.stm_services = STMManager(session)
        self.memory_retrieval_services = MemoryRetrievalServices(session)
        self.retrieval_services = RetrievalServices(
            session=session,
            chunk_queries=ChunkQuery(session),
            embedding=resources.embedding,
            vector_store=resources.vector_store,
        )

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

    def _sanitize_for_log(self, value: Any, max_len: int = 300) -> Any:
        """
        Sanitize log payloads to keep observability safe and compact.
        """
        if isinstance(value, str):
            cleaned = value.strip()
            if len(cleaned) <= max_len:
                return cleaned
            return cleaned[:max_len] + "..."
        if isinstance(value, list):
            return value[:8]
        if isinstance(value, dict):
            sanitized: Dict[str, Any] = {}
            for key, item in value.items():
                sanitized[key] = self._sanitize_for_log(item, max_len=max_len)
            return sanitized
        return value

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

    def _extract_conversation_id(self, context: Dict[str, Any]) -> Optional[UUID]:
        """
        Extract conversation ID from context if present and valid.

        Args:
            context (Dict[str, Any]): Request context.

        Returns:
            Optional[UUID]: Parsed conversation UUID.
        """
        raw_conversation_id = context.get("conversation_id") or context.get("conversationId")
        if not raw_conversation_id:
            return None

        try:
            return UUID(str(raw_conversation_id))
        except Exception:
            return None

    def _resolve_forced_agent(self, context: Dict[str, Any]) -> Optional[str]:
        """
        Resolve explicitly requested agent from request context, if valid.

        Accepts aliases from frontend such as `code`, `document_agent`, etc.
        """
        raw_agent = (context.get("agent_name") or context.get("agent")).strip() if isinstance(context, dict) and (context.get("agent_name") or context.get("agent")) else None
        if not raw_agent:
            return None

        mention_resolution = self.mention_services._resolve_mention(raw_agent)
        candidate = mention_resolution or str(raw_agent).strip().lower()
        if self.resources.agent_registry.get_agent(candidate):
            return candidate
        return None

    def _map_extension_agent(self, context: Dict[str, Any]) -> Optional[str]:
        """
        Deterministic file-extension agent selection for upload workflows.
        """
        extension = str(context.get("file_extension", "")).lower().lstrip(".")
        if not extension:
            return None

        extension_agent_map = {
            "csv": "data_agent",
            "xlsx": "data_agent",
            "pdf": "document_agent",
            "docx": "document_agent",
            "txt": "document_agent",
            "md": "document_agent",
            "jpg": "image_agent",
            "jpeg": "image_agent",
            "png": "image_agent",
        }
        mapped = extension_agent_map.get(extension)
        if mapped and self.resources.agent_registry.get_agent(mapped):
            return mapped
        return None

    async def _build_memory_context(
        self,
        user_id: UUID,
        conversation_id: Optional[UUID],
        query_text: str,
    ) -> Tuple[Dict[str, Any], List[Dict[str, str]]]:
        """
        Build memory context using existing STM and LTM services.

        Args:
            user_id (UUID): User ID.
            conversation_id (Optional[UUID]): Conversation ID.
            query_text (str): User query text.

Also, I had messaged @Navin Panchal regarding demo API related updates and he told me that “Currently there is no such updates” and told me that he will let me know if there any other python backend related task.
        Returns:
            Tuple[Dict[str, Any], List[Dict[str, str]]]: Memory payload and tool errors.
        """
        memory_context: Dict[str, Any] = {
            "stm_messages": [],
            "ltm_memories": [],
        }
        tool_errors: List[Dict[str, str]] = []

        if conversation_id:
            try:
                memory_context["stm_messages"] = await self.stm_services.get_stm_messages(
                    conversation_id=conversation_id,
                    user_id=user_id,
                )
            except Exception as exc:
                logger.exception("STM retrieval failed for conversation_id=%s", conversation_id)
                tool_errors.append(
                    {
                        "tool": "stm",
                        "error": str(exc),
                    }
                )

        try:
            ltm_memories = await self.memory_retrieval_services.retrieve_relevant_memories(
                user_id=user_id,
                query_text=query_text,
            )
            memory_context["ltm_memories"] = (ltm_memories or {}).get("data", []) or []
        except Exception as exc:
            logger.exception("LTM retrieval failed for user_id=%s", user_id)
            tool_errors.append(
                {
                    "tool": "ltm",
                    "error": str(exc),
                }
            )

        return memory_context, tool_errors

    async def _build_retrieval_context(
        self,
        user_id: UUID,
        conversation_id: Optional[UUID],
        query_text: str,
    ) -> Tuple[Dict[str, Any], List[Dict[str, str]]]:
        """
        Build retrieved file context using existing vector retrieval services.

        Args:
            user_id (UUID): User ID.
            conversation_id (Optional[UUID]): Conversation ID.
            query_text (str): User query text.

        Returns:
            Tuple[Dict[str, Any], List[Dict[str, str]]]: Retrieval payload and tool errors.
        """
        payload: Dict[str, Any] = {
            "retrieval_chunks": [],
            "retrieval_context": "",
        }
        errors: List[Dict[str, str]] = []

        if not conversation_id:
            return payload, errors

        try:
            result = await self.retrieval_services.retrieve(
                query=query_text,
                user_id=user_id,
                conversation_id=conversation_id,
                top_k=5,
            )
            chunks = (result or {}).get("data", []) or []
            payload["retrieval_chunks"] = chunks
            payload["retrieval_context"] = self.retrieval_services.build_retrieval_context(chunks)
        except Exception as exc:
            logger.exception("Vector retrieval failed for conversation_id=%s", conversation_id)
            errors.append(
                {
                    "tool": "vector_search",
                    "error": str(exc),
                }
            )

        return payload, errors

    async def query_agent(
        self,
        payload: AgentQueryRequest,
        user_id: UUID,
    ) -> Dict[str, Any]:
        """
        Route query to selected agent with root-agent decision and mention override.

        Edge cases handled:
            - Empty query / mention-only query
            - Invalid/unknown @mentions
            - Multiple mentions (last valid mention wins)
            - Memory and retrieval failures with graceful degradation
            - Agent execution failure with fallback to general agent

        Args:
            payload (AgentQueryRequest): User query payload.
            user_id (UUID): User ID.

        Returns:
            Dict[str, Any]: Standard API response.
        """
        self._validate_payload(payload)
        started_at = perf_counter()

        raw_query = payload.query.strip()
        context = self._resolve_file_context(user_id=user_id, context=payload.context)
        context["user_id"] = str(user_id)

        state_key = self._build_state_key(user_id=user_id, context=context)
        previous_context = self.resources.agent_state_manager.get_context(state_key)
        merged_context = dict(previous_context)
        merged_context.update(context)

        mention_result = self.mention_services.parse(raw_query)
        query_text = mention_result.cleaned_query.strip() if mention_result.cleaned_query else raw_query
        if not query_text:
            self.bad_request(message="Query cannot be empty after removing @mentions.")

        forced_agent = self._resolve_forced_agent(merged_context)
        if forced_agent:
            decision = RootAgentDecision(
                agent=forced_agent,
                confidence=1.0,
                reasoning="Agent forced by frontend selection.",
                use_memory=True,
                use_files=bool(str(merged_context.get("file_extension", "")).strip()),
            )
        elif mention_result.selected_agent:
            decision = RootAgentDecision(
                agent=mention_result.selected_agent,
                confidence=1.0,
                reasoning="Agent overridden by @mention.",
                use_memory=True,
                use_files=bool(
                    str(merged_context.get("file_extension", "")).strip()
                ),
            )
        else:
            extension_agent = self._map_extension_agent(merged_context)
            if extension_agent:
                decision = RootAgentDecision(
                    agent=extension_agent,
                    confidence=0.95,
                    reasoning="Agent selected by file extension.",
                    use_memory=True,
                    use_files=True,
                )
            else:
                try:
                    decision = self.root_agent_services.decide(
                        query=query_text,
                        context=merged_context,
                    )
                except ValueError as exc:
                    self.bad_request(message=str(exc))

        selected_agent = decision.agent
        logger.warning(
            "Agent orchestration selected user_id=%s agent=%s reasoning=%s confidence=%.2f",
            user_id,
            selected_agent,
            decision.reasoning,
            decision.confidence,
        )
        steps: List[str] = ["agent_selected"]
        tool_errors: List[Dict[str, str]] = []
        tool_called = False

        merged_context["agent_name"] = selected_agent
        merged_context["root_decision"] = decision.model_dump()
        merged_context["mention_result"] = mention_result.model_dump()
        merged_context["query_without_mentions"] = query_text

        conversation_id = self._extract_conversation_id(merged_context)

        if decision.use_memory:
            memory_payload, memory_errors = await self._build_memory_context(
                user_id=user_id,
                conversation_id=conversation_id,
                query_text=query_text,
            )
            merged_context.update(memory_payload)
            tool_errors.extend(memory_errors)
            tool_called = True

        if decision.use_files:
            retrieval_payload, retrieval_errors = await self._build_retrieval_context(
                user_id=user_id,
                conversation_id=conversation_id,
                query_text=query_text,
            )
            merged_context.update(retrieval_payload)
            tool_errors.extend(retrieval_errors)
            tool_called = tool_called or bool(
                retrieval_payload.get("retrieval_context") or retrieval_errors
            )

        steps.append("tool_called")

        fallback_used = False
        execution_failed = False
        try:
            result = await self.resources.agent_router.route(
                query=query_text,
                context=merged_context,
            )
        except Exception as exc:
            logger.exception("Agent routing failed for user_id=%s", user_id)
            tool_errors.append(
                {
                    "tool": "agent_execution",
                    "error": str(exc),
                }
            )
            fallback_used = True
            execution_failed = True

            fallback_agent = self.resources.agent_registry.get_agent("general_assistant")
            if not fallback_agent:
                self.internal_server_error(message="Failed to process agent query.")

            result = await fallback_agent.handle(query=query_text, context=merged_context)
            selected_agent = "general_assistant"

        steps.append("response_generated")

        response_text = result.get("response", "")
        metadata = result.get("metadata", {})
        metadata.update(
            {
                "root_decision": decision.model_dump(),
                "mention": mention_result.model_dump(),
                "tool_errors": tool_errors,
                "tool_called": tool_called,
                "fallback_used": fallback_used,
            }
        )
        if mention_result.invalid_mentions:
            metadata["mention_suggestions"] = mention_result.suggestions

        status_payload = AgentStatus(
            active_agent=selected_agent,
            status="failed" if execution_failed else "completed",
            steps=steps,
        )

        self.resources.agent_state_manager.merge_context(state_key, merged_context)
        self.resources.agent_state_manager.set_current_agent(state_key, selected_agent)
        self.resources.agent_state_manager.set_last_status(
            state_key,
            status_payload.model_dump(),
        )
        self.resources.agent_state_manager.append_interaction(
            state_key=state_key,
            query=query_text,
            response=response_text,
            agent_name=selected_agent,
            metadata={
                **metadata,
                "agent_status": status_payload.model_dump(),
            },
        )

        elapsed_ms = round((perf_counter() - started_at) * 1000, 2)
        tooling_metadata = metadata.get("tooling", {}) if isinstance(metadata, dict) else {}
        logger.warning(
            "Agent execution complete user_id=%s agent=%s tools=%s execution_type=%s elapsed_ms=%s fallback_used=%s",
            user_id,
            selected_agent,
            self._sanitize_for_log(tooling_metadata.get("selected_tools", [])),
            tooling_metadata.get("execution_type"),
            elapsed_ms,
            fallback_used,
        )

        return self.ok(
            message="Agent query handled successfully",
            data={
                "agent": selected_agent,
                "response": response_text,
                "metadata": metadata,
                "agent_status": status_payload.model_dump(),
            },
        )
