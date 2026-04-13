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
from backend.app.agent_framework.tools.tool_selector import ToolSelectionEngine


class _FakeModelResponse:
    def __init__(self, text: str) -> None:
        self.text = text


class _FakeModels:
    def __init__(self, text: str) -> None:
        self._text = text

    def generate_content(self, model: str, contents: str):
        del model, contents
        return _FakeModelResponse(self._text)


class _FakeGeminiClient:
    def __init__(self, text: str) -> None:
        self.model = "fake-model"
        self.client = type("_FakeClient", (), {"models": _FakeModels(text)})()


class TestToolSelectionEngine(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        registry = ToolRegistry()
        registry.register_tool(
            ToolDefinition(
                name="web_search",
                description="",
                input_schema={"type": "object"},
                output_schema={"type": "object"},
                supported_agents=["research_agent"],
            )
        )
        registry.register_tool(
            ToolDefinition(
                name="summarizer",
                description="",
                input_schema={"type": "object"},
                output_schema={"type": "object"},
                supported_agents=["research_agent"],
            )
        )
        self.mcp_client = MCPClient(registry=registry)

    async def test_rule_based_selection(self) -> None:
        selector = ToolSelectionEngine(mcp_client=self.mcp_client, llm_client=None)

        plan = await selector.select(
            agent_name="research_agent",
            query="Search latest AI news and summarize",
            context={},
        )

        self.assertIn("web_search", plan.tools)
        self.assertIn("summarizer", plan.tools)
        self.assertEqual(plan.source, "rule")

    async def test_llm_fallback_selection(self) -> None:
        fake_llm = _FakeGeminiClient(
            '{"tools": ["summarizer"], "execution_type": "sequential"}'
        )
        selector = ToolSelectionEngine(mcp_client=self.mcp_client, llm_client=fake_llm)

        plan = await selector.select(
            agent_name="research_agent",
            query="Please make this concise.",
            context={},
        )

        self.assertEqual(plan.tools, ["summarizer"])
        self.assertEqual(plan.execution_type, "sequential")
        self.assertEqual(plan.source, "llm")


if __name__ == "__main__":
    unittest.main()
