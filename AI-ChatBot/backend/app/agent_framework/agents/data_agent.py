import logging
from typing import Any, Dict

from backend.app.agent_framework.agents.base_agent import BaseAgent
from backend.app.agent_framework.tools.result_processor import ToolResultProcessor
from backend.app.agent_framework.tools.tool_executor import ToolExecutionEngine
from backend.app.agent_framework.tools.tool_selector import ToolSelectionEngine
from backend.app.core.llm.gemini_client import GeminiClient
from backend.app.parser.parser_registry import ParserRegistry


logger = logging.getLogger(__name__)


class DataAgent(BaseAgent):
    """
    Agent for CSV/Excel analysis workflows.
    """

    def __init__(
        self,
        parser_registry: ParserRegistry,
        llm_client: GeminiClient | None = None,
        tool_selector: ToolSelectionEngine | None = None,
        tool_executor: ToolExecutionEngine | None = None,
        tool_result_processor: ToolResultProcessor | None = None,
    ) -> None:
        """
        Initialize Data agent.

        Args:
            parser_registry (ParserRegistry): Parser registry for file parsing.
            llm_client (optional): Optional LLM client instance.
        """
        super().__init__(
            name="data_agent",
            description="Handles CSV and Excel data analysis requests.",
            supported_tasks=[
                "csv",
                "excel",
                "xlsx",
                "data",
                "dataset",
                "table",
                "analysis",
                "analyze",
            ],
            llm_client=llm_client,
            tool_selector=tool_selector,
            tool_executor=tool_executor,
            tool_result_processor=tool_result_processor,
        )
        self.parser_registry = parser_registry

    async def handle(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle data analysis query.

        Args:
            query (str): User query.
            context (Dict[str, Any]): Extra context.

        Returns:
            Dict[str, Any]: Response payload.
        """
        file_path = context.get("file_path")
        file_extension = context.get("file_extension", "")
        parsed_text = context.get("parsed_text", "")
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

        if file_path and file_extension in {"csv", "xlsx"}:
            try:
                parser = self.parser_registry.get_parser(file_extension)
                parsed_text = await parser.parse(file_path)
                tools_used.append("tabular_parser")
            except Exception:
                logger.exception("Data parsing failed for file=%s", file_path)
                parsed_text = ""

        if parsed_text:
            prompt = (
                "System Role: You are DataAgent.\n"
                "Constraints: Focus on tabular reasoning, calculations, and clear assumptions.\n\n"
            )
            if context_block:
                prompt += f"{context_block}\n\n"
            if tool_context_block:
                prompt += f"{tool_context_block}\n\n"
            prompt += (
                f"User Query: {query}\n\n"
                f"Table Content:\n{parsed_text[:6000]}"
            )
            try:
                response_text = await self.generate_llm_response(prompt)
            except Exception:
                response_text = "I could not analyze the tabular content due to an internal error."
        else:
            response_text = (
                "Please provide a CSV or XLSX file context (`file_path` and `file_extension`) "
                "or parsed table text to perform data analysis."
            )

        return {
            "agent": self.name,
            "response": self.format_agent_output(response_text),
            "metadata": {
                "type": "data",
                "file_extension": file_extension or None,
                "has_data_context": bool(parsed_text),
                "tools_used": tools_used,
                "tooling": tooling.get("tooling_metadata", {}),
            },
        }
