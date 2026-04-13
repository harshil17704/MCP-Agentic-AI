import logging
from typing import Any, Dict

from backend.app.agent_framework.agents.base_agent import BaseAgent
from backend.app.agent_framework.tools.result_processor import ToolResultProcessor
from backend.app.agent_framework.tools.tool_executor import ToolExecutionEngine
from backend.app.agent_framework.tools.tool_selector import ToolSelectionEngine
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
        tool_selector: ToolSelectionEngine | None = None,
        tool_executor: ToolExecutionEngine | None = None,
        tool_result_processor: ToolResultProcessor | None = None,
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
            tool_selector=tool_selector,
            tool_executor=tool_executor,
            tool_result_processor=tool_result_processor,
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

        if file_path and file_extension in {"jpg", "jpeg", "png"}:
            try:
                parser = self.parser_registry.get_parser(file_extension)
                parsed_text = await parser.parse(file_path)
                tools_used.append("image_parser")
            except Exception:
                logger.exception("Image parsing failed for file=%s", file_path)
                parsed_text = ""

        if parsed_text:
            prompt = (
                "System Role: You are ImageAgent.\n"
                "Constraints: Describe visuals precisely, avoid unsupported assumptions, "
                "and be explicit when image evidence is insufficient.\n\n"
            )
            if context_block:
                prompt += f"{context_block}\n\n"
            if tool_context_block:
                prompt += f"{tool_context_block}\n\n"
            prompt += (
                f"User Query: {query}\n\n"
                f"Image Context:\n{parsed_text[:5000]}"
            )
            try:
                response_text = await self.generate_llm_response(prompt)
            except Exception:
                response_text = "I could not process this image request due to an internal error."
        else:
            response_text = (
                "Please provide image context (`file_path` + `file_extension`) "
                "for image understanding. For generation requests, provide the desired style and subject."
            )

        return {
            "agent": self.name,
            "response": self.format_agent_output(response_text),
            "metadata": {
                "type": "image",
                "file_extension": file_extension or None,
                "has_image_context": bool(parsed_text),
                "tools_used": tools_used,
                "tooling": tooling.get("tooling_metadata", {}),
            },
        }
