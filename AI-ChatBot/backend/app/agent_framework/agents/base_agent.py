import logging
from abc import ABC, abstractmethod
from time import perf_counter
from typing import Any, Dict, List, Optional

from backend.app.agent_framework.tools.result_processor import ToolResultProcessor
from backend.app.agent_framework.tools.tool_executor import ToolExecutionEngine
from backend.app.agent_framework.tools.tool_selector import ToolSelectionEngine
from backend.app.core.llm.gemini_client import GeminiClient


logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Base class for all agents in the agent framework.

    Attributes:
        name (str): Unique name of the agent.
        description (str): Human-readable description of agent purpose.
        supported_tasks (List[str]): Optional task/keyword hints for routing.
        llm_client (Optional[GeminiClient]): Optional LLM client for text generation.
    """

    def __init__(
        self,
        name: str,
        description: str,
        supported_tasks: Optional[List[str]] = None,
        llm_client: Optional[GeminiClient] = None,
        tool_selector: Optional[ToolSelectionEngine] = None,
        tool_executor: Optional[ToolExecutionEngine] = None,
        tool_result_processor: Optional[ToolResultProcessor] = None,
    ) -> None:
        """
        Initialize a base agent.

        Args:
            name (str): Agent name.
            description (str): Agent description.
            supported_tasks (Optional[List[str]]): Optional route hints.
            llm_client (Optional[GeminiClient]): Optional LLM client.
        """
        self.name = name
        self.description = description
        self.supported_tasks = supported_tasks or []
        self.llm_client = llm_client
        self.tool_selector = tool_selector
        self.tool_executor = tool_executor
        self.tool_result_processor = tool_result_processor

    def can_handle(self, query: str) -> bool:
        """
        Check whether this agent can handle a query.

        Args:
            query (str): User query.

        Returns:
            bool: True when query matches this agent's tasks.
        """
        if not query:
            return False

        query_lower = query.lower()
        return any(keyword.lower() in query_lower for keyword in self.supported_tasks)

    def score_query(self, query: str) -> int:
        """
        Compute a routing score for this query.

        Args:
            query (str): User query.

        Returns:
            int: Route score where higher is better.
        """
        if not self.can_handle(query):
            return 0

        query_lower = query.lower()
        return sum(
            1 for keyword in self.supported_tasks if keyword.lower() in query_lower
        )

    async def generate_llm_response(self, prompt: str) -> str:
        """
        Generate text response using the configured LLM client.

        Args:
            prompt (str): Prompt text.

        Returns:
            str: Generated response text.
        """
        if not self.llm_client:
            return "LLM client is not configured for this agent."

        try:
            response = self.llm_client.client.models.generate_content(
                model=self.llm_client.model,
                contents=prompt,
            )
            text = getattr(response, "text", None)
            if not text:
                return "I could not generate a response for this request."
            return text.strip()
        except Exception:
            logger.exception("LLM generation failed for agent=%s", self.name)
            return "I encountered an issue while generating the response."

    def build_context_block(self, context: Dict[str, Any]) -> str:
        """
        Build optional context section used by specialized agents.

        Args:
            context (Dict[str, Any]): Runtime context payload.

        Returns:
            str: Prompt-ready context block.
        """
        blocks: List[str] = []

        stm_messages = context.get("stm_messages") or []
        if stm_messages:
            stm_lines = []
            for item in stm_messages:
                role = getattr(item, "role", None) or item.get("role", "user")
                content = getattr(item, "content", None) or item.get("content", "")
                stm_lines.append(f"{str(role).upper()}: {content}")
            blocks.append("RECENT CONVERSATION:\n" + "\n".join(stm_lines))

        ltm_memories = context.get("ltm_memories") or []
        if ltm_memories:
            memory_lines = []
            for item in ltm_memories:
                content = getattr(item, "content", None) or item.get("content", "")
                if content:
                    memory_lines.append(f"- {content}")
            if memory_lines:
                blocks.append("LONG-TERM MEMORY:\n" + "\n".join(memory_lines))

        retrieval_context = context.get("retrieval_context")
        if retrieval_context:
            blocks.append(f"RETRIEVED FILE CONTEXT:\n{retrieval_context}")

        return "\n\n".join(blocks).strip()

    def format_agent_output(self, response_text: str) -> str:
        """
        Apply lightweight, consistent response formatting.

        Args:
            response_text (str): Raw response text.

        Returns:
            str: Formatted response text.
        """
        cleaned = (response_text or "").strip()
        if not cleaned:
            return "I could not generate a useful response for this request."
        return cleaned

    async def run_tool_pipeline(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run MCP tool selection + execution pipeline for this agent.

        Args:
            query (str): User query.
            context (Dict[str, Any]): Runtime context.

        Returns:
            Dict[str, Any]: Tooling execution payload for prompt/metadata.
        """
        if not self.tool_selector or not self.tool_executor or not self.tool_result_processor:
            return {
                "tool_called": False,
                "tool_context_block": "",
                "tooling_metadata": {
                    "enabled": False,
                    "reason": "tooling_not_configured",
                },
            }

        start = perf_counter()
        try:
            plan = await self.tool_selector.select(
                agent_name=self.name,
                query=query,
                context=context,
            )
            if not plan.tools:
                return {
                    "tool_called": False,
                    "tool_context_block": "",
                    "tooling_metadata": {
                        "enabled": True,
                        "selected_tools": [],
                        "selection_source": plan.source,
                        "reasoning": plan.reasoning,
                    },
                }

            execution = await self.tool_executor.execute(
                agent_name=self.name,
                query=query,
                context=context,
                plan=plan,
            )
            processed = self.tool_result_processor.process(execution)

            duration_ms = round((perf_counter() - start) * 1000, 2)
            logger.warning(
                "MCP tooling completed agent=%s tools=%s execution_type=%s duration_ms=%s",
                self.name,
                plan.tools,
                plan.execution_type,
                duration_ms,
            )

            metadata = dict(processed.metadata)
            metadata["enabled"] = True
            metadata["duration_ms"] = duration_ms

            return {
                "tool_called": bool(plan.tools),
                "tool_context_block": processed.merged_text,
                "tooling_metadata": metadata,
            }
        except Exception as exc:
            logger.exception("MCP tooling failed for agent=%s", self.name)
            return {
                "tool_called": False,
                "tool_context_block": "",
                "tooling_metadata": {
                    "enabled": True,
                    "error": str(exc),
                },
            }

    @abstractmethod
    async def handle(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle the query and return a standardized response payload.

        Args:
            query (str): User query.
            context (Dict[str, Any]): Additional request/user/session context.

        Returns:
            Dict[str, Any]: Agent response payload.
        """
        raise NotImplementedError
