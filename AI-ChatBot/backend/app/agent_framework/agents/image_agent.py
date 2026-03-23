import logging
from typing import Any, Dict

from backend.app.agent_framework.agents.base_agent import BaseAgent
from backend.app.core.llm.gemini_client import GeminiClient
from backend.app.parser.parser_registry import ParserRegistry


logger = logging.getLogger(__name__)


class ImageAgent(BaseAgent):
    """
    Agent for image understanding and prompt-based image generation guidance.
    """

    def __init__(
        self,
        parser_registry: ParserRegistry,
        llm_client: GeminiClient | None = None,
    ) -> None:
        """
        Initialize Image agent.

        Args:
            parser_registry (ParserRegistry): Parser registry for image parsing.
            llm_client (optional): Optional LLM client instance.
        """
        super().__init__(
            name="image_agent",
            description="Handles image understanding and image-generation prompts.",
            supported_tasks=[
                "image",
                "photo",
                "picture",
                "visual",
                "generate image",
                "describe image",
            ],
            llm_client=llm_client,
        )
        self.parser_registry = parser_registry

    async def handle(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle image query.

        Args:
            query (str): User query.
            context (Dict[str, Any]): Extra context.

        Returns:
            Dict[str, Any]: Response payload.
        """
        file_path = context.get("file_path")
        file_extension = context.get("file_extension", "")
        parsed_text = context.get("parsed_text", "")

        if file_path and file_extension in {"jpg", "jpeg", "png"}:
            try:
                parser = self.parser_registry.get_parser(file_extension)
                parsed_text = await parser.parse(file_path)
            except Exception:
                logger.exception("Image parsing failed for file=%s", file_path)
                parsed_text = ""

        if parsed_text:
            prompt = (
                "You are an image understanding assistant. "
                "Use the image description context and answer the user request.\n\n"
                f"User Query: {query}\n\n"
                f"Image Context:\n{parsed_text[:5000]}"
            )
            response_text = await self.generate_llm_response(prompt)
        else:
            response_text = (
                "Please provide image context (`file_path` + `file_extension`) "
                "for image understanding. For generation requests, provide the desired style and subject."
            )

        return {
            "agent": self.name,
            "response": response_text,
            "metadata": {
                "type": "image",
                "file_extension": file_extension or None,
                "has_image_context": bool(parsed_text),
            },
        }
