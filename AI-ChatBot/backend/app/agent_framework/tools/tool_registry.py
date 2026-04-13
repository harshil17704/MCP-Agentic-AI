from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Awaitable, Callable, Dict, List, Optional

from backend.app.agent_framework.tools.tool_models import ToolDefinition


logger = logging.getLogger(__name__)

ToolHandler = Callable[[Dict[str, Any], Dict[str, Any]], Awaitable[Dict[str, Any]]]


class ToolRegistry:
    """Central registry for MCP tool metadata and handlers."""

    def __init__(self, config_path: Optional[str] = None) -> None:
        self._definitions: Dict[str, ToolDefinition] = {}
        self._handlers: Dict[str, ToolHandler] = {}
        self._config_path = config_path

        if config_path:
            self.load_from_config(config_path)

    def load_from_config(self, config_path: str) -> None:
        """Load tool definitions from JSON config."""
        path = Path(config_path)
        if not path.exists():
            logger.warning("Tool config path does not exist: %s", config_path)
            return

        with path.open("r", encoding="utf-8") as fp:
            payload = json.load(fp)

        tools = payload.get("tools", []) if isinstance(payload, dict) else []
        for raw in tools:
            definition = ToolDefinition(
                name=raw["name"],
                description=raw.get("description", ""),
                input_schema=raw.get("input_schema", {"type": "object"}),
                output_schema=raw.get("output_schema", {"type": "object"}),
                supported_agents=raw.get("supported_agents", []),
                tags=raw.get("tags", []),
                transport=raw.get("transport", "internal"),
                endpoint=raw.get("endpoint"),
                method=raw.get("method", "POST"),
                timeout_seconds=float(raw.get("timeout_seconds", 12.0)),
                retries=int(raw.get("retries", 1)),
                parallel_safe=bool(raw.get("parallel_safe", True)),
            )
            self.register_tool(definition)

        logger.info("Loaded %s MCP tool definitions", len(self._definitions))

    def register_tool(self, definition: ToolDefinition) -> None:
        """Register or overwrite a tool definition."""
        self._definitions[definition.name] = definition

    def register_handler(self, tool_name: str, handler: ToolHandler) -> None:
        """Register async callable handler for an internal tool."""
        self._handlers[tool_name] = handler

    def get_tool(self, tool_name: str) -> Optional[ToolDefinition]:
        """Fetch definition by tool name."""
        return self._definitions.get(tool_name)

    def get_handler(self, tool_name: str) -> Optional[ToolHandler]:
        """Fetch registered internal handler."""
        return self._handlers.get(tool_name)

    def get_tools_for_agent(self, agent_name: str) -> List[ToolDefinition]:
        """Return all tools supported by a given agent."""
        return [
            definition
            for definition in self._definitions.values()
            if agent_name in definition.supported_agents
        ]

    def list_tools(self) -> List[ToolDefinition]:
        """Return all registered tool definitions."""
        return list(self._definitions.values())
