from dataclasses import dataclass

from backend.app.agent_framework.agents.code_agent import CodeAgent
from backend.app.agent_framework.agents.data_agent import DataAgent
from backend.app.agent_framework.agents.document_agent import DocumentAgent
from backend.app.agent_framework.agents.general_assistant_agent import (
    GeneralAssistantAgent,
)
from backend.app.agent_framework.agents.image_agent import ImageAgent
from backend.app.agent_framework.agents.research_agent import ResearchAgent
from backend.app.agent_framework.registry.agent_registry import AgentRegistry
from backend.app.agent_framework.router.agent_router import AgentRouter
from backend.app.agent_framework.state.agent_state_manager import AgentStateManager
from backend.app.agent_framework.tools.tooling_bootstrap import (
    MCPToolingSystem,
    build_mcp_tooling_system,
)
from backend.app.core.llm.gemini_client import GeminiClient
from backend.app.parser.parser_registry import ParserRegistry


@dataclass
class AgentSystem:
    """
    Container for all core components of the agent framework.
    """

    registry: AgentRegistry
    router: AgentRouter
    state_manager: AgentStateManager
    tooling: MCPToolingSystem


def build_agent_system(llm_client: GeminiClient) -> AgentSystem:
    """
    Build and wire the full agent framework system.

    Args:
        llm_client (GeminiClient): Shared LLM client resource.

    Returns:
        AgentSystem: Fully initialized agent framework components.
    """
    parser_registry = ParserRegistry()
    tooling_system = build_mcp_tooling_system(llm_client=llm_client)

    registry = AgentRegistry()
    registry.register_agent(
        GeneralAssistantAgent(
            llm_client=llm_client,
            tool_selector=tooling_system.selector,
            tool_executor=tooling_system.executor,
            tool_result_processor=tooling_system.result_processor,
        )
    )
    registry.register_agent(
        ResearchAgent(
            llm_client=llm_client,
            tool_selector=tooling_system.selector,
            tool_executor=tooling_system.executor,
            tool_result_processor=tooling_system.result_processor,
        )
    )
    registry.register_agent(
        CodeAgent(
            llm_client=llm_client,
            tool_selector=tooling_system.selector,
            tool_executor=tooling_system.executor,
            tool_result_processor=tooling_system.result_processor,
        )
    )
    registry.register_agent(
        DataAgent(
            parser_registry=parser_registry,
            llm_client=llm_client,
            tool_selector=tooling_system.selector,
            tool_executor=tooling_system.executor,
            tool_result_processor=tooling_system.result_processor,
        )
    )
    registry.register_agent(
        DocumentAgent(
            parser_registry=parser_registry,
            llm_client=llm_client,
            tool_selector=tooling_system.selector,
            tool_executor=tooling_system.executor,
            tool_result_processor=tooling_system.result_processor,
        )
    )
    registry.register_agent(
        ImageAgent(
            parser_registry=parser_registry,
            llm_client=llm_client,
            tool_selector=tooling_system.selector,
            tool_executor=tooling_system.executor,
            tool_result_processor=tooling_system.result_processor,
        )
    )

    router = AgentRouter(
        registry=registry,
        fallback_agent_name="general_assistant",
    )
    state_manager = AgentStateManager()

    return AgentSystem(
        registry=registry,
        router=router,
        state_manager=state_manager,
        tooling=tooling_system,
    )
