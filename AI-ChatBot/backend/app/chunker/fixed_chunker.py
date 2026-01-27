from typing import List
from backend.app.chunker.base_chunker import BaseChunker


class FixedChunker(BaseChunker):
    """
    Splits text into fixed-size chunks.
    """

    def __init__(self, chunk_size: int = 1000):
        self.chunk_size = chunk_size

    def chunk(self, text: str) -> List[str]:
        chunks = []
        start = 0

        while start < len(text):
            end = start + self.chunk_size
            chunks.append(text[start:end])
            start = end

        return chunks
