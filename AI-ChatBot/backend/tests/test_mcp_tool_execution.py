import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.agent_framework.tools.mcp_client import MCPClient
from backend.app.agent_framework.tools.tool_executor import ToolExecutionEngine
from backend.app.agent_framework.tools.tool_models import ToolDefinition, ToolSelectionPlan
from backend.app.agent_framework.tools.tool_registry import ToolRegistry


class TestToolExecutionEngine(unittest.IsolatedAsyncioTestCase):
    async def test_sequential_chaining(self) -> None:
        registry = ToolRegistry()
        registry.register_tool(
            ToolDefinition(
                name="step_one",
                description="",
                input_schema={"type": "object"},
                output_schema={"type": "object"},
                supported_agents=["test_agent"],
            )
        )
        registry.register_tool(
            ToolDefinition(
                name="step_two",
                description="",
                input_schema={"type": "object"},
                output_schema={"type": "object"},
                supported_agents=["test_agent"],
            )
        )

        async def _step_one(payload, context):
            del payload, context
            return {"value": "A"}

        async def _step_two(payload, context):
            del context
            prev = payload.get("previous_output", {})
            return {"value": f"{prev.get('value', '')}B"}

        registry.register_handler("step_one", _step_one)
        registry.register_handler("step_two", _step_two)

        engine = ToolExecutionEngine(mcp_client=MCPClient(registry=registry))
        plan = ToolSelectionPlan(tools=["step_one", "step_two"], execution_type="sequential")

        result = await engine.execute(
            agent_name="test_agent",
            query="test",
            context={},
            plan=plan,
        )

        self.assertEqual(len(result.results), 2)
        self.assertTrue(all(item.success for item in result.results))
        self.assertEqual(result.results[-1].output.get("value"), "AB")

    async def test_partial_failure_and_guard_limit(self) -> None:
        registry = ToolRegistry()
        registry.register_tool(
            ToolDefinition(
                name="ok_tool",
                description="",
                input_schema={"type": "object"},
                output_schema={"type": "object"},
                supported_agents=["test_agent"],
            )
        )

        async def _ok_tool(payload, context):
            del payload, context
            return {"ok": True}

        registry.register_handler("ok_tool", _ok_tool)

        engine = ToolExecutionEngine(
            mcp_client=MCPClient(registry=registry),
            max_tool_calls=1,
        )
        plan = ToolSelectionPlan(
            tools=["ok_tool", "missing_tool"],
            execution_type="sequential",
        )

        result = await engine.execute(
            agent_name="test_agent",
            query="test",
            context={},
            plan=plan,
        )

        self.assertEqual(len(result.results), 1)
        self.assertFalse(result.partial_failure)
        self.assertTrue(result.results[0].success)


if __name__ == "__main__":
    unittest.main()
