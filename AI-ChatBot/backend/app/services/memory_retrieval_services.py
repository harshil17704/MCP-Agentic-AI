from uuid import UUID
from typing import List

from backend.app.services.base_services import BaseService
from backend.app.repository.user_memory_query import UserMemoryQuery
from backend.app.models.user_memory import UserMemory, MemoryType

from backend.app.core.vector.store.chroma_store import ChromaVectorStore
from backend.app.core.embeddings.sentence_transformer_embedding import SentenceTransformerEmbedding

class MemoryRetrievalServices(BaseService):
    """
    Service Class for handling memory retrieval-related operations.
    Args:
        BaseService : Base service class for common functionality.
    """
    def __init__(self, session):
        self.session = session
        self.user_memory_queries = UserMemoryQuery(session)
        self.embedding = SentenceTransformerEmbedding()
        self.vector_store = ChromaVectorStore(name="user_long_term_memory")

    def index_memory(self, memory : UserMemory):
        """
        This is the function used to embed and store a UserMemory in ChromaDB.
        """
        embed = self.embedding.embed(memory.content)
        self.vector_store.add(
            ids=[str(memory.id)],
            embeddings=[embed],
            documents=[memory.content],
            metadatas=[{
                "user_id": str(memory.user_id),
                "memory_type": memory.memory_type.value,
                "importance": memory.importance_score,
                "is_active": True,
            }],
        )

    async def retrieve_relevant_memories(self, user_id : UUID, query_text : str, top_k : int = 5):
        """This is the function for retrieving sematically relevant memories for a user.

        Args:
            user_id (UUID): User ID
            query_text (str): User Text
            top_k (int, optional): Top k Memories. Defaults to 5.
        """
        query_embedding = await self.embedding.embed(query_text)
        query_vector = query_embedding[0]
        filters = {
            "$and": [
                {"user_id": {"$eq": str(user_id)}},
                {"is_active": {"$eq": True}}
            ]
        }
        results = self.vector_store.query(
            query_vector = query_vector,
            n_results=top_k,
            filters=filters
        )
        if not results or not results.get("ids"):
            return []

        memory_ids = [UUID(mem_id) for mem_id in results["ids"][0]]

        memories : List[UserMemory] = []
        for memory_id in memory_ids:
            memory = self.session.get(UserMemory, memory_id)
            if memory and memory.is_active:
                memories.append(memory)

        return self.ok(message = "Relevant Memories Retrieved Successfully", data = memories)
