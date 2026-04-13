from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from backend.app.agent_framework.tools.mcp_client import MCPClient
from backend.app.agent_framework.tools.result_processor import ToolResultProcessor
from backend.app.agent_framework.tools.tool_executor import ToolExecutionEngine
from backend.app.agent_framework.tools.tool_handlers import ToolHandlers
from backend.app.agent_framework.tools.tool_registry import ToolRegistry
from backend.app.agent_framework.tools.tool_selector import ToolSelectionEngine
from backend.app.core.config import settings
from backend.app.core.llm.gemini_client import GeminiClient


@dataclass
class MCPToolingSystem:
    """Container for MCP tooling components."""

    registry: ToolRegistry
    mcp_client: MCPClient
    selector: ToolSelectionEngine
    executor: ToolExecutionEngine
    result_processor: ToolResultProcessor


def build_mcp_tooling_system(llm_client: GeminiClient | None = None) -> MCPToolingSystem:
    """Build and wire MCP tooling stack."""
    default_config = (
        Path(__file__).resolve().parent / "config" / "tool_registry.json"
    )
    config_path = settings.MCP_TOOL_REGISTRY_CONFIG_PATH or str(default_config)

    registry = ToolRegistry(config_path=config_path)
    handlers = ToolHandlers(llm_client=llm_client)

    registry.register_handler("web_search", handlers.web_search)
    registry.register_handler("scraper", handlers.scraper)
    registry.register_handler("summarizer", handlers.summarizer)
    registry.register_handler("code_executor", handlers.code_executor)
    registry.register_handler("linter", handlers.linter)
    registry.register_handler("csv_parser", handlers.csv_parser)
    registry.register_handler("dataframe_query", handlers.dataframe_query)
    registry.register_handler("pdf_parser", handlers.pdf_parser)
    registry.register_handler("semantic_search", handlers.semantic_search)
    registry.register_handler("ocr", handlers.ocr)
    registry.register_handler("caption_generator", handlers.caption_generator)
    registry.register_handler("memory_lookup", handlers.memory_lookup)

    mcp_client = MCPClient(
        registry=registry,
        default_timeout_seconds=settings.MCP_TOOL_TIMEOUT_SECONDS,
        max_retries=settings.MCP_TOOL_MAX_RETRIES,
    )
    selector = ToolSelectionEngine(mcp_client=mcp_client, llm_client=llm_client)
    executor = ToolExecutionEngine(
        mcp_client=mcp_client,
        max_tool_calls=settings.MCP_MAX_TOOL_CALLS,
        max_chain_depth=settings.MCP_MAX_CHAIN_DEPTH,
        max_payload_chars=settings.MCP_MAX_TOOL_PAYLOAD_CHARS,
    )
    processor = ToolResultProcessor()

    return MCPToolingSystem(
        registry=registry,
        mcp_client=mcp_client,
        selector=selector,
        executor=executor,
        result_processor=processor,
    )
