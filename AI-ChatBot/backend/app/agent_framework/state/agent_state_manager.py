from threading import RLock
from typing import Any, Dict, List, Optional


class AgentStateManager:
    """
    In-memory state manager for user/session agent interactions.
    """

    def __init__(self) -> None:
        """
        Initialize state manager.
        """
        self._state: Dict[str, Dict[str, Any]] = {}
        self._lock = RLock()

    def get_state(self, state_key: str) -> Dict[str, Any]:
        """
        Retrieve or initialize state for a key.

        Args:
            state_key (str): User/session scoped state key.

        Returns:
            Dict[str, Any]: State payload.
        """
        with self._lock:
            if state_key not in self._state:
                self._state[state_key] = {
                    "history": [],
                    "current_agent": None,
                    "context": {},
                    "last_status": None,
                }
            return self._state[state_key]

    def set_current_agent(self, state_key: str, agent_name: str) -> None:
        """
        Update current active agent for this state key.

        Args:
            state_key (str): User/session scoped key.
            agent_name (str): Selected agent name.
        """
        with self._lock:
            state = self.get_state(state_key)
            state["current_agent"] = agent_name

    def append_interaction(
        self,
        state_key: str,
        query: str,
        response: str,
        agent_name: str,
        metadata: Dict[str, Any],
    ) -> None:
        """
        Append query-response interaction into history.

        Args:
            state_key (str): User/session scoped key.
            query (str): User query.
            response (str): Agent response.
            agent_name (str): Agent name.
            metadata (Dict[str, Any]): Additional metadata.
        """
        with self._lock:
            state = self.get_state(state_key)
            state["history"].append(
                {
                    "query": query,
                    "response": response,
                    "agent": agent_name,
                    "metadata": metadata,
                }
            )

    def merge_context(self, state_key: str, context: Dict[str, Any]) -> None:
        """
        Merge context into existing state context.

        Args:
            state_key (str): User/session scoped key.
            context (Dict[str, Any]): Context data to merge.
        """
        with self._lock:
            state = self.get_state(state_key)
            state["context"].update(context)

    def get_history(self, state_key: str) -> List[Dict[str, Any]]:
        """
        Get interaction history for a state key.

        Args:
            state_key (str): User/session scoped key.

        Returns:
            List[Dict[str, Any]]: Interaction history.
        """
        state = self.get_state(state_key)
        return state["history"]

    def get_context(self, state_key: str) -> Dict[str, Any]:
        """
        Get merged context for state key.

        Args:
            state_key (str): User/session scoped key.

        Returns:
            Dict[str, Any]: Stored context payload.
        """
        state = self.get_state(state_key)
        return state["context"]

    def get_current_agent(self, state_key: str) -> Optional[str]:
        """
        Get current active agent for a state key.

        Args:
            state_key (str): User/session scoped key.

        Returns:
            Optional[str]: Active agent name if available.
        """
        state = self.get_state(state_key)
        return state.get("current_agent")

    def set_last_status(self, state_key: str, status: Dict[str, Any]) -> None:
        """
        Store latest agent status payload for observability.

        Args:
            state_key (str): User/session scoped key.
            status (Dict[str, Any]): Status payload.
        """
        with self._lock:
            state = self.get_state(state_key)
            state["last_status"] = status

    def clear_state(self, state_key: str) -> None:
        """
        Remove full state for a key.

        Args:
            state_key (str): User/session scoped key.
        """
        with self._lock:
            if state_key in self._state:
                del self._state[state_key]
