import asyncio
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.agent_framework.tools.mcp_client import MCPClient
from backend.app.agent_framework.tools.tool_models import ToolDefinition
from backend.app.agent_framework.tools.tool_registry import ToolRegistry


class TestMCPClientFailures(unittest.IsolatedAsyncioTestCase):
    async def test_tool_not_found(self) -> None:
        client = MCPClient(registry=ToolRegistry())
        result = await client.invoke_tool("missing_tool", payload={}, context={})
        self.assertFalse(result.success)
        self.assertEqual(result.error, "tool_not_found")

    async def test_invalid_input_schema(self) -> None:
        registry = ToolRegistry()
        registry.register_tool(
            ToolDefinition(
                name="strict_tool",
                description="",
                input_schema={
                    "type": "object",
                    "properties": {"required_field": {"type": "string"}},
                    "required": ["required_field"],
                    "additionalProperties": False,
                },
                output_schema={"type": "object"},
                supported_agents=["test_agent"],
            )
        )

        async def _strict_tool(payload, context):
            del payload, context
            return {"ok": True}

        registry.register_handler("strict_tool", _strict_tool)
        client = MCPClient(registry=registry)

        result = await client.invoke_tool("strict_tool", payload={}, context={})
        self.assertFalse(result.success)
        self.assertIn("invalid_input_schema", result.error or "")

    async def test_timeout_and_malformed_output(self) -> None:
        registry = ToolRegistry()
        registry.register_tool(
            ToolDefinition(
                name="slow_tool",
                description="",
                input_schema={"type": "object"},
                output_schema={"type": "object"},
                supported_agents=["test_agent"],
                timeout_seconds=0.01,
                retries=0,
            )
        )
        registry.register_tool(
            ToolDefinition(
                name="bad_output_tool",
                description="",
                input_schema={"type": "object"},
                output_schema={"type": "object", "required": ["ok"], "properties": {"ok": {"type": "boolean"}}},
                supported_agents=["test_agent"],
                retries=0,
            )
        )

        async def _slow_tool(payload, context):
            del payload, context
            await asyncio.sleep(0.1)
            return {"ok": True}

        async def _bad_output(payload, context):
            del payload, context
            return None

        registry.register_handler("slow_tool", _slow_tool)
        registry.register_handler("bad_output_tool", _bad_output)
        client = MCPClient(registry=registry)

        slow_result = await client.invoke_tool("slow_tool", payload={}, context={})
        bad_result = await client.invoke_tool("bad_output_tool", payload={}, context={})

        self.assertFalse(slow_result.success)
        self.assertEqual(slow_result.error, "timeout")
        self.assertFalse(bad_result.success)
        self.assertIn("empty_or_malformed_output", bad_result.error or "")


if __name__ == "__main__":
    unittest.main()
