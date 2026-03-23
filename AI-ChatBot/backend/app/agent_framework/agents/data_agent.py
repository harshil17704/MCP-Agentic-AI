import logging
from typing import Any, Dict

from backend.app.agent_framework.agents.base_agent import BaseAgent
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

        if file_path and file_extension in {"csv", "xlsx"}:
            try:
                parser = self.parser_registry.get_parser(file_extension)
                parsed_text = await parser.parse(file_path)
            except Exception:
                logger.exception("Data parsing failed for file=%s", file_path)
                parsed_text = ""

        if parsed_text:
            prompt = (
                "You are a data analysis assistant. "
                "Based on the tabular content below, answer the user query clearly.\n\n"
                f"User Query: {query}\n\n"
                f"Table Content:\n{parsed_text[:6000]}"
            )
            response_text = await self.generate_llm_response(prompt)
        else:
            response_text = (
                "Please provide a CSV or XLSX file context (`file_path` and `file_extension`) "
                "or parsed table text to perform data analysis."
            )

        return {
            "agent": self.name,
            "response": response_text,
            "metadata": {
                "type": "data",
                "file_extension": file_extension or None,
                "has_data_context": bool(parsed_text),
            },
        }
