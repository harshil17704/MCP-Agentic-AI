from abc import ABC, abstractmethod
from typing import List


class BaseChunker(ABC):
    """
    Abstract base class for all chunkers.
    """

    @abstractmethod
    def chunk(self, text: str) -> List[str]:
        """
        Splits text into chunks and returns a list of chunks.
        """
        pass
