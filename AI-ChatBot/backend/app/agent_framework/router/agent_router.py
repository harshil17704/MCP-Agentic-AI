import logging
from typing import Any, Dict

from backend.app.agent_framework.agents.base_agent import BaseAgent
from backend.app.agent_framework.registry.agent_registry import AgentRegistry


logger = logging.getLogger(__name__)


class AgentRouter:
    """
    Routes incoming queries to the most suitable registered agent.
    """

    def __init__(self, registry: AgentRegistry, fallback_agent_name: str) -> None:
        """
        Initialize router with registry and fallback agent.

        Args:
            registry (AgentRegistry): Agent registry.
            fallback_agent_name (str): Name of fallback agent.
        """
        self.registry = registry
        self.fallback_agent_name = fallback_agent_name

    def select_agent(self, query: str, context: Dict[str, Any]) -> BaseAgent:
        """
        Select the best agent based on context and query scoring.

        Args:
            query (str): User query.
            context (Dict[str, Any]): Request context.

        Returns:
            BaseAgent: Selected agent.
        """
        forced_agent = context.get("agent_name")
        if forced_agent:
            agent = self.registry.get_agent(forced_agent)
            if agent:
                logger.warning("Agent forced by context: %s", forced_agent)
                return agent

        fallback_agent = self.registry.get_agent(self.fallback_agent_name)
        if not fallback_agent:
            raise RuntimeError("Fallback agent is not registered.")

        file_extension = str(context.get("file_extension", "")).lower()
        extension_agent_map = {
            "csv": "data_agent",
            "xlsx": "data_agent",
            "pdf": "document_agent",
            "docx": "document_agent",
            "txt": "document_agent",
            "md": "document_agent",
            "jpg": "image_agent",
            "jpeg": "image_agent",
            "png": "image_agent",
        }

        mapped_agent_name = extension_agent_map.get(file_extension)
        if mapped_agent_name:
            mapped_agent = self.registry.get_agent(mapped_agent_name)
            if mapped_agent:
                logger.warning(
                    "Agent selected by file extension: %s -> %s",
                    file_extension,
                    mapped_agent_name,
                )
                return mapped_agent

        best_agent = fallback_agent
        best_score = 0
        for agent in self.registry.get_all_agents():
            if agent.name == self.fallback_agent_name:
                continue

            score = agent.score_query(query)
            if score > best_score:
                best_score = score
                best_agent = agent

        logger.warning(
            "Agent selected: %s (score=%s) for query=%s",
            best_agent.name,
            best_score,
            query,
        )
        return best_agent

    async def route(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Route query to selected agent and return response.

        Args:
            query (str): User query.
            context (Dict[str, Any]): Request context.

        Returns:
            Dict[str, Any]: Agent response payload.
        """
        selected_agent = self.select_agent(query=query, context=context)
        return await selected_agent.handle(query=query, context=context)
