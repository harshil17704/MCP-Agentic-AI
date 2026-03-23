from typing import Dict, List, Optional

from backend.app.agent_framework.agents.base_agent import BaseAgent


class AgentRegistry:
    """
    Registry for dynamic agent registration and retrieval.
    """

    def __init__(self) -> None:
        """
        Initialize an empty agent registry.
        """
        self._agents: Dict[str, BaseAgent] = {}

    def register_agent(self, agent: BaseAgent) -> None:
        """
        Register an agent instance.

        Args:
            agent (BaseAgent): Agent to register.
        """
        self._agents[agent.name] = agent

    def remove_agent(self, agent_name: str) -> bool:
        """
        Remove an agent by name.

        Args:
            agent_name (str): Agent name.

        Returns:
            bool: True if removed, else False.
        """
        if agent_name not in self._agents:
            return False
        del self._agents[agent_name]
        return True

    def get_agent(self, agent_name: str) -> Optional[BaseAgent]:
        """
        Get agent by name.

        Args:
            agent_name (str): Agent name.

        Returns:
            Optional[BaseAgent]: Matching agent or None.
        """
        return self._agents.get(agent_name)

    def get_all_agents(self) -> List[BaseAgent]:
        """
        Return all registered agents.

        Returns:
            List[BaseAgent]: Registered agents.
        """
        return list(self._agents.values())
