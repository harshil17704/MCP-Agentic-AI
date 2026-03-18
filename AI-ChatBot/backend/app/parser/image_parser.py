from google import genai
from PIL import Image
import numpy as np
import io

from backend.app.parser.base_parser import BaseParser
from backend.app.core.config import settings

class ImageParser(BaseParser):
    """
    Image parser using EasyOCR for robust text extraction.
    """

    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model = "gemini-2.5-flash"

    async def parse(self, file_path: str) -> str:
        # Read image
        with open(file_path, "rb") as f:
            image_bytes = f.read()

        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

        # 2. Gemini prompt
        prompt = (
            "Describe this image in detail so the description can be used "
            "as contextual knowledge for answering future questions."
        )

        # 3. Generate description
        response = self.client.models.generate_content(
            model=self.model,
            contents=[prompt, image],
        )

        if not response or not response.text:
            raise RuntimeError("Gemini returned empty response for image")

        return response.text.strip()
