import logging
from typing import Any, Dict

from backend.app.agent_framework.agents.base_agent import BaseAgent
from backend.app.core.llm.gemini_client import GeminiClient
from backend.app.parser.parser_registry import ParserRegistry


logger = logging.getLogger(__name__)


class DocumentAgent(BaseAgent):
    """
    Agent for PDF/DOCX parsing, summarization, and question answering.
    """

    def __init__(
        self,
        parser_registry: ParserRegistry,
        llm_client: GeminiClient | None = None,
    ) -> None:
        """
        Initialize Document agent.

        Args:
            parser_registry (ParserRegistry): Parser registry for file parsing.
            llm_client (optional): Optional LLM client instance.
        """
        super().__init__(
            name="document_agent",
            description="Handles PDF and DOCX understanding tasks.",
            supported_tasks=[
                "pdf",
                "docx",
                "document",
                "summarize document",
                "extract",
                "report",
                "qa document",
            ],
            llm_client=llm_client,
        )
        self.parser_registry = parser_registry

    async def handle(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle document query.

        Args:
            query (str): User query.
            context (Dict[str, Any]): Extra context.

        Returns:
            Dict[str, Any]: Response payload.
        """
        file_path = context.get("file_path")
        file_extension = context.get("file_extension", "")
        parsed_text = context.get("parsed_text", "")

        if file_path and file_extension in {"pdf", "docx", "txt", "md"}:
            try:
                parser = self.parser_registry.get_parser(file_extension)
                parsed_text = await parser.parse(file_path)
            except Exception:
                logger.exception("Document parsing failed for file=%s", file_path)
                parsed_text = ""

        if parsed_text:
            prompt = (
                "You are a document assistant. "
                "Use the provided document content to answer the user query.\n\n"
                f"User Query: {query}\n\n"
                f"Document Content:\n{parsed_text[:7000]}"
            )
            response_text = await self.generate_llm_response(prompt)
        else:
            response_text = (
                "Please provide a document context (`file_path` + `file_extension`) "
                "or parsed document text for summarization and question answering."
            )

        return {
            "agent": self.name,
            "response": response_text,
            "metadata": {
                "type": "document",
                "file_extension": file_extension or None,
                "has_document_context": bool(parsed_text),
            },
        }
