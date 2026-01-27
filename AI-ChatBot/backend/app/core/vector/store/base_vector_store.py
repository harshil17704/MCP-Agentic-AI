from abc import ABC, abstractmethod
from typing import List, Dict, Any


class BaseVectorStore(ABC):
    """
    Abstract base class for all vector stores.
    """

    @abstractmethod
    def add_vectors(
        self,
        ids: List[str],
        vectors: List[List[float]],
        documents: List[str],
        metadatas: List[Dict[str, Any]]
    ):
        pass

    @abstractmethod
    def query(
        self,
        query_vector: List[float],
        n_results: int = 5,
        filters: Dict[str, Any] = None
    ):
        pass

    @abstractmethod
    def delete(self, ids: List[str]):
        pass
