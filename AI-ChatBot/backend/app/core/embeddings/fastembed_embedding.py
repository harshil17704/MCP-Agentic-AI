from typing import List
from fastembed import TextEmbedding

from backend.app.core.embeddings.base_embedding import BaseEmbedding


class FastEmbedEmbedding(BaseEmbedding):
    def __init__(self, model_name: str):
        self.model = TextEmbedding(model_name)

    async def embed(self, texts: List[str]) -> List[List[float]]:
        return [list(vec) for vec in self.model.embed(texts)]

    def dimension(self) -> int:
        return len(next(self.model.embed(["test"])))
