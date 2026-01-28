import easyocr
from PIL import Image
import numpy as np

from backend.app.parser.base_parser import BaseParser


class ImageParser(BaseParser):
    """
    Image parser using EasyOCR for robust text extraction.
    """

    def __init__(self):
        # Load once (important for performance)
        self.reader = easyocr.Reader(
            ["en"],  # language
            gpu=False  # set True if GPU available
        )

    async def parse(self, file_path: str) -> str:
        # Read image
        image = Image.open(file_path).convert("RGB")
        image_np = np.array(image)

        # OCR
        results = self.reader.readtext(image_np)

        # Extract text only
        texts = [text for _, text, conf in results if conf > 0.3]

        final_text = " ".join(texts).strip()

        # Hard validation
        if len(final_text) < 10:
            raise ValueError("EasyOCR produced insufficient text")

        return final_text
