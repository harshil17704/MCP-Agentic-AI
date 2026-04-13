import logging
from dataclasses import dataclass
from fastapi import Request

from backend.app.agent_framework.bootstrap import build_agent_system
from backend.app.agent_framework.registry.agent_registry import AgentRegistry
from backend.app.agent_framework.router.agent_router import AgentRouter
from backend.app.agent_framework.state.agent_state_manager import AgentStateManager
from backend.app.agent_framework.tools.mcp_client import MCPClient
from backend.app.agent_framework.tools.result_processor import ToolResultProcessor
from backend.app.agent_framework.tools.tool_executor import ToolExecutionEngine
from backend.app.agent_framework.tools.tool_registry import ToolRegistry
from backend.app.agent_framework.tools.tool_selector import ToolSelectionEngine
from backend.app.core.embeddings.sentence_transformer_embedding import (
    SentenceTransformerEmbedding,
)
from backend.app.core.llm.gemini_client import GeminiClient
from backend.app.core.vector.store.chroma_store import ChromaVectorStore


logger = logging.getLogger(__name__)


@dataclass
class AppResources:
    embedding: SentenceTransformerEmbedding
    vector_store: ChromaVectorStore
    llm_client: GeminiClient
    agent_registry: AgentRegistry
    agent_router: AgentRouter
    agent_state_manager: AgentStateManager
    tool_registry: ToolRegistry
    mcp_client: MCPClient
    tool_selector: ToolSelectionEngine
    tool_executor: ToolExecutionEngine
    tool_result_processor: ToolResultProcessor

    @classmethod
    def load(cls) -> "AppResources":
        """
        This is the class method used for loading shared application resources like embedding models, vector stores, and LLM clients. This method is called during the application startup to initialize these resources once and reuse them across the application.

        Returns:
            AppResources: Resources
        """
        logger.info("Loading shared application resources")
        embedding = SentenceTransformerEmbedding()
        vector_store = ChromaVectorStore()
        llm_client = GeminiClient()
        agent_system = build_agent_system(llm_client=llm_client)
        logger.info("Shared application resources loaded successfully")
        return cls(
            embedding=embedding,
            vector_store=vector_store,
            llm_client=llm_client,
            agent_registry=agent_system.registry,
            agent_router=agent_system.router,
            agent_state_manager=agent_system.state_manager,
            tool_registry=agent_system.tooling.registry,
            mcp_client=agent_system.tooling.mcp_client,
            tool_selector=agent_system.tooling.selector,
            tool_executor=agent_system.tooling.executor,
            tool_result_processor=agent_system.tooling.result_processor,
        )


def get_app_resources(request: Request) -> AppResources:
    """This is the dependency function used for fetching the shared application resources in route handlers and services. It retrieves the resources from the application state, which were initialized during startup."""
    return request.app.state.resources
