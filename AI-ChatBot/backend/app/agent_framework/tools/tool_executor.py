from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict, List

from backend.app.agent_framework.tools.mcp_client import MCPClient
from backend.app.agent_framework.tools.tool_models import (
    ToolExecutionResult,
    ToolInvocationResult,
    ToolSelectionPlan,
)


logger = logging.getLogger(__name__)


class ToolExecutionEngine:
    """Executes selected tools with chaining, limits, and partial-failure handling."""

    def __init__(
        self,
        mcp_client: MCPClient,
        max_tool_calls: int = 5,
        max_chain_depth: int = 5,
        max_payload_chars: int = 12000,
    ) -> None:
        self.mcp_client = mcp_client
        self.max_tool_calls = max_tool_calls
        self.max_chain_depth = max_chain_depth
        self.max_payload_chars = max_payload_chars

    async def execute(
        self,
        agent_name: str,
        query: str,
        context: Dict[str, Any],
        plan: ToolSelectionPlan,
    ) -> ToolExecutionResult:
        """Execute selected tools and return normalized execution summary."""
        if not plan.tools:
            return ToolExecutionResult(plan=plan, context={"query": query})

        bounded_tools = plan.tools[: self.max_tool_calls]
        logger.warning(
            "Tool execution start agent=%s tools=%s execution_type=%s",
            agent_name,
            bounded_tools,
            plan.execution_type,
        )
        result = ToolExecutionResult(
            plan=ToolSelectionPlan(
                tools=bounded_tools,
                execution_type=plan.execution_type,
                source=plan.source,
                reasoning=plan.reasoning,
            ),
            context={
                "query": query,
                "agent": agent_name,
                "execution_type": plan.execution_type,
            },
        )

        if plan.execution_type == "parallel":
            if not self._is_parallel_safe(bounded_tools):
                result.context["parallel_downgraded"] = True
                await self._execute_sequential(bounded_tools, query, context, result)
            else:
                await self._execute_parallel(bounded_tools, query, context, result)
            return result

        await self._execute_sequential(bounded_tools, query, context, result)
        return result

    def _is_parallel_safe(self, tools: List[str]) -> bool:
        for name in tools:
            definition = self.mcp_client.registry.get_tool(name)
            if not definition or not definition.parallel_safe:
                return False
        return True

    async def _execute_parallel(
        self,
        tools: List[str],
        query: str,
        context: Dict[str, Any],
        result: ToolExecutionResult,
    ) -> None:
        tasks = []
        for tool_name in tools:
            payload = self._build_payload(
                tool_name=tool_name,
                query=query,
                context=context,
                previous_output={},
                execution_context=result.context,
            )
            tasks.append(self.mcp_client.invoke_tool(tool_name, payload=payload, context=context))

        responses = await asyncio.gather(*tasks, return_exceptions=True)
        for index, item in enumerate(responses):
            if isinstance(item, Exception):
                invocation = ToolInvocationResult(
                    tool=tools[index],
                    success=False,
                    error=str(item),
                )
            else:
                invocation = item

            result.results.append(invocation)
            if not invocation.success:
                result.partial_failure = True

    async def _execute_sequential(
        self,
        tools: List[str],
        query: str,
        context: Dict[str, Any],
        result: ToolExecutionResult,
    ) -> None:
        previous_output: Dict[str, Any] = {}
        repeated_counts: Dict[str, int] = {}

        for index, tool_name in enumerate(tools):
            if index >= self.max_chain_depth:
                result.partial_failure = True
                result.halted_reason = "max_chain_depth_reached"
                return

            repeated_counts[tool_name] = repeated_counts.get(tool_name, 0) + 1
            if repeated_counts[tool_name] > 2:
                result.partial_failure = True
                result.halted_reason = "potential_infinite_loop_detected"
                return

            payload = self._build_payload(
                tool_name=tool_name,
                query=query,
                context=context,
                previous_output=previous_output,
                execution_context=result.context,
            )
            invocation = await self.mcp_client.invoke_tool(tool_name, payload=payload, context=context)
            result.results.append(invocation)
            logger.warning(
                "Tool step completed tool=%s success=%s",
                tool_name,
                invocation.success,
            )

            if invocation.success:
                previous_output = invocation.output
                result.context["last_success_tool"] = tool_name
                result.context["last_success_output"] = invocation.output
                if invocation.output.get("stop_chain") is True:
                    result.halted_reason = f"chain_stopped_by_{tool_name}"
                    return
            else:
                result.partial_failure = True
                result.context.setdefault("failed_tools", []).append(tool_name)
                if context.get("stop_on_tool_error"):
                    result.halted_reason = f"stopped_on_error_{tool_name}"
                    return

    def _build_payload(
        self,
        tool_name: str,
        query: str,
        context: Dict[str, Any],
        previous_output: Dict[str, Any],
        execution_context: Dict[str, Any],
    ) -> Dict[str, Any]:
        tool_overrides = context.get("tool_inputs", {}) if isinstance(context, dict) else {}
        payload: Dict[str, Any] = {
            "query": query,
            "tool": tool_name,
            "previous_output": previous_output,
            "execution_context": execution_context,
            "context": self._compact_context(context),
        }

        if isinstance(tool_overrides, dict) and isinstance(tool_overrides.get(tool_name), dict):
            payload.update(tool_overrides[tool_name])

        payload_text = str(payload)
        if len(payload_text) > self.max_payload_chars:
            payload["context"] = {
                "warning": "payload_truncated",
                "query": query[:3000],
            }
        return payload

    def _compact_context(self, context: Dict[str, Any]) -> Dict[str, Any]:
        compact: Dict[str, Any] = {}
        for key in [
            "file_path",
            "file_extension",
            "parsed_text",
            "retrieval_context",
            "retrieval_chunks",
            "stm_messages",
            "ltm_memories",
            "conversation_id",
            "user_id",
        ]:
            value = context.get(key)
            if not value:
                continue
            if isinstance(value, str) and len(value) > 3000:
                compact[key] = value[:3000] + "..."
            elif isinstance(value, list) and len(value) > 8:
                compact[key] = value[:8]
            else:
                compact[key] = value
        return compact
