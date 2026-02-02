from abc import ABC, abstractmethod
from typing import List


class BaseEmbedding(ABC):
    """
    Abstract base class for all embedding providers.
    """

    @abstractmethod
    async def embed(self, texts: List[str]) -> List[List[float]]:
        """
        Convert a list of texts into vectors.
        """
        pass

    @abstractmethod
    def dimension(self) -> int:
        """
        Return embedding vector dimension.
        """
        pass
