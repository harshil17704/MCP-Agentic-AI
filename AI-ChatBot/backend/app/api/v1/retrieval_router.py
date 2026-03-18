from fastapi import Depends
from sqlmodel import Session
from typing import Optional, List
from uuid import UUID

from backend.app.api.v1.base_router import create_base_router
from backend.app.dependencies.auth_dependencies import get_current_user
from backend.app.dependencies.db_dependencies import get_session

from backend.app.services.retrieval_services import RetrievalServices
from backend.app.repository.chunk_query import ChunkQuery
from backend.app.core.embeddings.sentence_transformer_embedding import SentenceTransformerEmbedding
from backend.app.core.vector.store.chroma_store import ChromaVectorStore

from backend.app.models.user import User
from backend.app.schemas.retrieval import RetrievalRequest

router = create_base_router(prefix = "/retrieve", tags=["Retrieval"])


@router.post("/")
async def retrieve_documents(payload : RetrievalRequest, user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """This is the route function for retrieving the document data.

    Args:
        payload (RetrievalRequest): Query, Conversation ID and top k chunks details.
        user (User, optional): User ID. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """
    chunk_queries = ChunkQuery(session)
    sentence_transformer_embedding = SentenceTransformerEmbedding()
    vector_store = ChromaVectorStore()
    retrieval_services = RetrievalServices(session, chunk_queries = chunk_queries, embedding = sentence_transformer_embedding, vector_store = vector_store)
    print("RETRIEVE ENDPOINT HIT")
    print("conversation_id =", payload.conversation_id)
    print("query =", payload.query)


    return await retrieval_services.retrieve(payload.query, user.id, payload.conversation_id, payload.top_k)
