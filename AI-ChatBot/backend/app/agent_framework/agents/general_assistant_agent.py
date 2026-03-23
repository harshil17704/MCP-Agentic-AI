from typing import Any, Dict

from backend.app.agent_framework.agents.base_agent import BaseAgent
from backend.app.core.llm.gemini_client import GeminiClient


class GeneralAssistantAgent(BaseAgent):
    """
    Default fallback agent for generic conversations.
    """

    def __init__(self, llm_client: GeminiClient | None = None) -> None:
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
        prompt = (
            "You are a helpful general assistant. "
            "Respond clearly and concisely to the user query.\n\n"
            f"User Query: {query}"
        )
        response_text = await self.generate_llm_response(prompt)
        return {
            "agent": self.name,
            "response": response_text,
            "metadata": {
                "type": "general",
            },
        }
