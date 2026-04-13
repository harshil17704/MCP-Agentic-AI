from __future__ import annotations

import asyncio
import logging
import time
from typing import Any, Dict, List, Optional

import httpx
from jsonschema import ValidationError, validate

from backend.app.agent_framework.tools.tool_models import ToolDefinition, ToolInvocationResult
from backend.app.agent_framework.tools.tool_registry import ToolRegistry


logger = logging.getLogger(__name__)


class MCPClient:
    """Reusable MCP client for tool discovery and invocation."""

    def __init__(
        self,
        registry: ToolRegistry,
        default_timeout_seconds: float = 12.0,
        max_retries: int = 2,
    ) -> None:
        self.registry = registry
        self.default_timeout_seconds = default_timeout_seconds
        self.max_retries = max_retries

    def discover_tools(self, agent_name: str) -> List[ToolDefinition]:
        """Discover tools available to an agent."""
        return self.registry.get_tools_for_agent(agent_name)

    async def invoke_tool(
        self,
        tool_name: str,
        payload: Dict[str, Any],
        context: Dict[str, Any],
    ) -> ToolInvocationResult:
        """Invoke a tool with validation, retry logic, and normalized output."""
        definition = self.registry.get_tool(tool_name)
        if not definition:
            return ToolInvocationResult(
                tool=tool_name,
                success=False,
                error="tool_not_found",
            )

        try:
            validate(instance=payload or {}, schema=definition.input_schema or {"type": "object"})
        except ValidationError as exc:
            logger.warning(
                "MCP input schema validation failed tool=%s error=%s",
                tool_name,
                str(exc),
            )
            return ToolInvocationResult(
                tool=tool_name,
                success=False,
                error=f"invalid_input_schema: {str(exc)}",
            )

        retries = max(0, min(5, definition.retries if definition.retries is not None else self.max_retries))
        start_time = time.perf_counter()
        last_error: Optional[str] = None
        last_status_code: Optional[int] = None

        for attempt in range(retries + 1):
            try:
                logger.info(
                    "MCP invoking tool=%s attempt=%s payload=%s",
                    tool_name,
                    attempt + 1,
                    self._sanitize(payload),
                )
                if definition.transport == "http":
                    output, status_code = await self._invoke_http_tool(
                        definition=definition,
                        payload=payload,
                        context=context,
                    )
                    last_status_code = status_code
                else:
                    output = await self._invoke_internal_tool(
                        definition=definition,
                        payload=payload,
                        context=context,
                    )
                    status_code = None

                normalized_output = self._normalize_output(output)
                if not normalized_output:
                    raise ValueError("empty_or_malformed_output")

                validate(
                    instance=normalized_output,
                    schema=definition.output_schema or {"type": "object"},
                )

                elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
                logger.info(
                    "MCP tool success tool=%s attempt=%s duration_ms=%s output=%s",
                    tool_name,
                    attempt + 1,
                    elapsed_ms,
                    self._sanitize(normalized_output),
                )
                return ToolInvocationResult(
                    tool=tool_name,
                    success=True,
                    output=normalized_output,
                    duration_ms=elapsed_ms,
                    status_code=status_code,
                )
            except asyncio.TimeoutError:
                last_error = "timeout"
            except ValidationError as exc:
                last_error = f"invalid_output_schema: {str(exc)}"
            except Exception as exc:
                last_error = str(exc)

            if attempt < retries:
                await asyncio.sleep(min(1.5, 0.25 * (attempt + 1)))

        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        logger.warning(
            "MCP tool failed tool=%s retries=%s duration_ms=%s error=%s",
            tool_name,
            retries,
            elapsed_ms,
            last_error,
        )
        return ToolInvocationResult(
            tool=tool_name,
            success=False,
            error=last_error or "unknown_error",
            duration_ms=elapsed_ms,
            status_code=last_status_code,
        )

    async def _invoke_internal_tool(
        self,
        definition: ToolDefinition,
        payload: Dict[str, Any],
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        handler = self.registry.get_handler(definition.name)
        if not handler:
            raise RuntimeError(f"internal handler not registered: {definition.name}")

        timeout = definition.timeout_seconds or self.default_timeout_seconds
        return await asyncio.wait_for(handler(payload or {}, context or {}), timeout=timeout)

    async def _invoke_http_tool(
        self,
        definition: ToolDefinition,
        payload: Dict[str, Any],
        context: Dict[str, Any],
    ) -> tuple[Dict[str, Any], int]:
        if not definition.endpoint:
            raise RuntimeError(f"HTTP endpoint missing for tool: {definition.name}")

        timeout = definition.timeout_seconds or self.default_timeout_seconds
        headers = context.get("mcp_http_headers") if isinstance(context, dict) else None
        method = (definition.method or "POST").upper()

        async with httpx.AsyncClient(timeout=timeout) as client:
            if method == "GET":
                response = await client.get(definition.endpoint, params=payload, headers=headers)
            else:
                response = await client.request(method, definition.endpoint, json=payload, headers=headers)

        response.raise_for_status()
        body = response.json() if response.content else {}
        if isinstance(body, dict):
            return body, response.status_code
        return {"result": body}, response.status_code

    def _normalize_output(self, output: Any) -> Dict[str, Any]:
        if output is None:
            return {}
        if isinstance(output, dict):
            return output
        if isinstance(output, list):
            return {"items": output}
        if isinstance(output, (str, int, float, bool)):
            return {"result": output}
        return {"result": str(output)}

    def _sanitize(self, value: Any, max_len: int = 240) -> Any:
        if isinstance(value, str):
            cleaned = value.strip()
            if len(cleaned) <= max_len:
                return cleaned
            return cleaned[:max_len] + "..."
        if isinstance(value, list):
            return [self._sanitize(item, max_len=max_len) for item in value[:5]]
        if isinstance(value, dict):
            return {
                key: self._sanitize(item, max_len=max_len)
                for key, item in list(value.items())[:20]
            }
        return value
