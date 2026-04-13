from typing import Any, Dict

from backend.app.agent_framework.agents.base_agent import BaseAgent
from backend.app.agent_framework.tools.result_processor import ToolResultProcessor
from backend.app.agent_framework.tools.tool_executor import ToolExecutionEngine
from backend.app.agent_framework.tools.tool_selector import ToolSelectionEngine
from backend.app.core.llm.gemini_client import GeminiClient


class GeneralAssistantAgent(BaseAgent):
    """
    Default fallback agent for generic conversations.
    """

    def __init__(
        self,
        llm_client: GeminiClient | None = None,
        tool_selector: ToolSelectionEngine | None = None,
        tool_executor: ToolExecutionEngine | None = None,
        tool_result_processor: ToolResultProcessor | None = None,
    ) -> None:
        """
        Initialize General Assistant agent.

        Args:
            llm_client (optional): Optional LLM client instance.
        """
        super().__init__(
            name="general_assistant",
            description="Handles general conversation and fallback requests.",
            supported_tasks=["general", "chat", "assistant", "help"],
            llm_client=llm_client,
            tool_selector=tool_selector,
            tool_executor=tool_executor,
            tool_result_processor=tool_result_processor,
        )

    def can_handle(self, query: str) -> bool:
        """
        Allow handling of all queries as default fallback.

        Args:
            query (str): User query.

        Returns:
            bool: Always True.
        """
        return True

    async def handle(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle general user query.

        Args:
            query (str): User query.
            context (Dict[str, Any]): Extra context.

        Returns:
            Dict[str, Any]: Response payload.
        """
        context_block = self.build_context_block(context=context)
        tools_used = []
        if context.get("stm_messages") or context.get("ltm_memories"):
            tools_used.append("memory")
        if context.get("retrieval_context"):
            tools_used.append("vector_search")
        tooling = await self.run_tool_pipeline(query=query, context=context)
        tool_context_block = tooling.get("tool_context_block", "")
        for item in tooling.get("tooling_metadata", {}).get("selected_tools", []):
            if item not in tools_used:
                tools_used.append(item)

        prompt = (
            "System Role: You are GeneralAgent.\n"
            "Constraints: Provide concise and accurate responses. If context is missing, "
            "state assumptions and avoid fabrication.\n\n"
        )
        if context_block:
            prompt += f"{context_block}\n\n"
        if tool_context_block:
            prompt += f"{tool_context_block}\n\n"
        prompt += f"User Query: {query}"

        try:
            response_text = await self.generate_llm_response(prompt)
        except Exception:
            response_text = "I ran into an issue while handling this request. Please try again."

        return {
            "agent": self.name,
            "response": self.format_agent_output(response_text),
            "metadata": {
                "type": "general",
                "tools_used": tools_used,
                "tooling": tooling.get("tooling_metadata", {}),
            },
        }
