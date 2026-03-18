from uuid import UUID
from typing import List, Dict, Any
import logging
from backend.app.services.base_services import BaseService
from backend.app.repository.chunk_query import ChunkQuery
from backend.app.core.vector.store.base_vector_store import BaseVectorStore
from backend.app.core.embeddings.base_embedding import BaseEmbedding

class RetrievalServices(BaseService):
    """
    Service Class for handling document retrieval-related operations.
    Args:
        BaseService : Base service class for common functionality.
    """
    def __init__(self, session, chunk_queries : ChunkQuery, embedding : BaseEmbedding, vector_store : BaseVectorStore):
        self.session = session
        self.chunk_queries = chunk_queries
        self.embedding = embedding
        self.vector_store = vector_store

    async def retrieve(self, query : str, user_id : UUID, conversation_id : UUID, top_k : int = 5) -> List[Dict[str, Any]]:
        """This is the function used for retrieving relavant chunks for a given query within a converation.

        Args:
            query (str): Question or context
            user_id (UUID): User OID
            conversation_id (UUID): Conversation ID
            top_k (int, optional): Top k Retrievals. Defaults to 5.

        Returns:
            List[Dict[str, Any]]: List of chunks
        """
        query_embedding = await self.embedding.embed([query])
        query_vector = query_embedding[0]
        image_keywords = ["invoice", "amount", "total", "gst", "tax", "bill", "price"]

        prefer_images = any(k in query.lower() for k in image_keywords)

        filters={
            "$and": [
                {"user_id": str(user_id)},
                {"conversation_id": str(conversation_id)},
            ]
        }

        if prefer_images:
            filters = {
                "$and": [
                    {"user_id": str(user_id)},
                    {"conversation_id": str(conversation_id)},
                    {"file_type": {"$in": ["jpg", "jpeg", "png"]}}
                ]
            }


        results = self.vector_store.query(
            query_vector=query_vector,
            n_results=top_k,
            filters=filters
        )

        chunk_ids = results.get("ids", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        if not chunk_ids:
            return self.ok(message = "No Relavant Chunks Retrieved", data=[])

        chunks = []
        for chunk_id, metadata in zip(chunk_ids, metadatas):
            file_id = UUID(metadata["file_id"])
            chunk = self.chunk_queries.get_chunk_by_id(
                UUID(chunk_id),
                user_id,
                conversation_id,
                file_id
            )
            if chunk:
                chunks.append(chunk)

        formatted_results = [
            {
                "chunk_id": chunk.id,
                "user_id": chunk.user_id,
                "conversation_id": chunk.conversation_id,
                "file_id": chunk.file_id,
                "chunk_index": chunk.chunk_index,
                "text": chunk.chunk_text,
            }
            for chunk in chunks
        ]
        print(f"VECTOR QUERY RESULTS = {formatted_results}")

        return self.ok(message="Retrieved Successfully", data = formatted_results)

    def build_retrieval_context(self, chunks: list[dict]) -> str:
        """
        This is the function for building the context from chunks.
        """
        if not chunks:
            return ""

        context_blocks = []
        for idx, chunk in enumerate(chunks, start=1):
            context_blocks.append(
                f"[Context {idx}]\n{chunk['text']}"
            )

        return "\n\n".join(context_blocks)
