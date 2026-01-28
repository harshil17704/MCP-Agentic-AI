from backend.app.core.config import settings
from backend.app.core.embeddings.base_embedding import BaseEmbedding
from backend.app.core.embeddings.fastembed_embedding import FastEmbedEmbedding
from backend.app.core.embeddings.gemini_embedding import GeminiEmbedding
from backend.app.core.embeddings.sentence_transformer_embedding import SentenceTransformerEmbedding


class EmbeddingFactory:
    """
    Returns the correct embedding provider at runtime.
    """

    @staticmethod
    def create() -> BaseEmbedding:
        provider = settings.PROVIDER.lower()
        model = settings.EMBEDDING_MODEL

        if provider == "fastembed":
            return FastEmbedEmbedding(model_name=model)

        if provider == "sentence_transformer":
            return SentenceTransformerEmbedding(model_name=model)

        if provider == "gemini":
            if not settings.GEMINI_API_KEY:
                raise ValueError("GEMINI_API_KEY not set")
            return GeminiEmbedding(
                api_key=settings.GEMINI_API_KEY,
                model_name=model
            )

        raise ValueError(f"Unsupported embedding provider: {provider}")
