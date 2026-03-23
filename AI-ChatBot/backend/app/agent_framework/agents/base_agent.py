import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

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
