import logging
from dataclasses import dataclass
from fastapi import Request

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
        logger.info("Shared application resources loaded successfully")
        return cls(
            embedding=embedding,
            vector_store=vector_store,
            llm_client=llm_client,
        )


def get_app_resources(request: Request) -> AppResources:
    """This is the dependency function used for fetching the shared application resources in route handlers and services. It retrieves the resources from the application state, which were initialized during startup."""
    return request.app.state.resources
