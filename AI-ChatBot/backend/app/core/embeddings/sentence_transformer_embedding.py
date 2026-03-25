import asyncio
from typing import List
from sentence_transformers import SentenceTransformer
from backend.app.core.embeddings.base_embedding import BaseEmbedding
from backend.app.core.config import settings


class SentenceTransformerEmbedding(BaseEmbedding):
    """
    Sentence Transformer based embedding generator.
    """
    _model_cache: dict[str, SentenceTransformer] = {}

    def __init__(self):
        self.model_name = settings.EMBEDDING_MODEL
        if self.model_name not in self._model_cache:
            self._model_cache[self.model_name] = SentenceTransformer(self.model_name)
        self.model = self._model_cache[self.model_name]

    async def embed(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts.
        """
        if not texts:
            return []

        embeddings = await asyncio.to_thread(
            self.model.encode,
            texts,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )

        # Convert numpy arrays to Python lists
        return embeddings.tolist()

    def dimension(self) -> int:
        return self.model.get_sentence_embedding_dimension()
