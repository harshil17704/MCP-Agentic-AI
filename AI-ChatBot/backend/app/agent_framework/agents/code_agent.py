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
        prompt = (
            "You are a senior software engineer. "
            "Help with code generation, explanation, or debugging. "
            "Be precise and production-focused.\n\n"
            f"Preferred Language: {language}\n"
            f"Query: {query}"
        )
        response_text = await self.generate_llm_response(prompt)

        return {
            "agent": self.name,
            "response": response_text,
            "metadata": {
                "type": "code",
                "language": language,
            },
        }
