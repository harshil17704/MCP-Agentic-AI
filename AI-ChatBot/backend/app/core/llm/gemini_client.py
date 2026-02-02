from google import genai
from typing import AsyncGenerator
from backend.app.core.config import settings


class GeminiClient:
    def __init__(self):
        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

        self.model = "gemini-2.5-flash"

    async def stream_response(self, prompt: str) -> AsyncGenerator[str, None]:
        response = self.client.models.generate_content_stream(
            model = self.model, contents=prompt
        )

        for chunk in response:
            if chunk.text:
                yield chunk.text
