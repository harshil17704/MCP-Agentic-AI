from typing import Any, Dict

from backend.app.agent_framework.agents.base_agent import BaseAgent
from backend.app.core.llm.gemini_client import GeminiClient


class CodeAgent(BaseAgent):
    """
    Agent for code generation, explanation, and debugging.
    """

    def __init__(self, llm_client: GeminiClient | None = None) -> None:
        """
        Initialize Code agent.

        Args:
            llm_client (optional): Optional LLM client instance.
        """
        super().__init__(
            name="code_agent",
            description="Handles coding tasks like generation, explanation, and debugging.",
            supported_tasks=[
                "code",
                "debug",
                "bug",
                "function",
                "class",
                "python",
                "javascript",
                "java",
                "error",
                "stack trace",
                "implement",
                "refactor",
            ],
            llm_client=llm_client,
        )

    async def handle(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle coding query.

        Args:
            query (str): User query.
            context (Dict[str, Any]): Extra context.

        Returns:
            Dict[str, Any]: Response payload.
        """
        language = context.get("language", "python")
        context_block = self.build_context_block(context=context)
        tools_used = []
        if context.get("stm_messages") or context.get("ltm_memories"):
            tools_used.append("memory")
        if context.get("retrieval_context"):
            tools_used.append("vector_search")
        if context.get("parsed_text"):
            tools_used.append("file_parser")

        prompt = (
            "System Role: You are CodeAgent.\n"
            "Constraints: Produce production-safe code guidance, explain tradeoffs, "
            "and avoid insecure patterns.\n\n"
            f"Preferred Language: {language}\n"
        )
        if context_block:
            prompt += f"{context_block}\n\n"
        prompt += f"User Query: {query}"

        try:
            response_text = await self.generate_llm_response(prompt)
        except Exception:
            response_text = (
                "I hit an error while processing this coding request. "
                "Please share the relevant snippet or try again."
            )

        return {
            "agent": self.name,
            "response": self.format_agent_output(response_text),
            "metadata": {
                "type": "code",
                "language": language,
                "tools_used": tools_used,
            },
        }
