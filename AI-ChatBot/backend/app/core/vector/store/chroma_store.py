from typing import List, Dict, Any, Optional
from backend.app.core.vector.store.base_vector_store import BaseVectorStore
from backend.app.core.vector.chromadb_client import ChromaClient
import os
from backend.app.core.config import settings

class ChromaVectorStore(BaseVectorStore):
    def __init__(self, name: str | None = None):
        os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)
        self.client = ChromaClient()
        if name is None:
            name = settings.CHROMA_COLLECTION_NAME

        self.collection = self.client.get_collection(
            name=name
        )

    def add_vectors(self, ids: List[str], vectors: List[List[float]], documents: List[str], metadatas: List[Dict[str, Any]]):
        self.collection.add(ids=ids, embeddings=vectors, documents=documents, metadatas=metadatas)

    def query(
        self,
        query_vector: List[float],
        n_results: int = 5,
        filters: Optional[Dict[str, Any]] = None
    ):
        return self.collection.query(
            query_embeddings=[query_vector],
            n_results=n_results,
            where=filters
        )

    def delete(self, ids: List[str]):
        self.collection.delete(ids=ids)
