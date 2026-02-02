from typing import List
from backend.app.core.embeddings.base_embedding import BaseEmbedding
from backend.app.core.config import settings
from google import genai


class GeminiEmbedding(BaseEmbedding):
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.model_name = settings.EMBEDDING_MODEL
        self.client = genai.Client(api_key=self.api_key)

    async def embed(self, texts: List[str]) -> List[List[float]]:
        all_embeddings = []

        for text in texts:
            response = self.client.models.embed_content(
                model=self.model_name,
                contents=text,
            )

            vector = response.embeddings[0].values
            all_embeddings.append(vector)

        return all_embeddings

    def dimension(self) -> int:
        return 768
