from backend.app.repository.base_query import BaseQuery
from backend.app.models.embeddings import Embeddings
from sqlmodel import select
from uuid import UUID
from datetime import datetime
from typing import List

class EmbeddingQuery(BaseQuery):
    """
    Query class for handing Embeddings of each chunk of file.

    Args:
        BaseQuery : Base Query class for common database operations.
    """
    def __init__(self, session):
        super().__init__(session)

    def create_embeddings(self, data, user_id : UUID, conversation_id : UUID, file_id : UUID, chunk_id : UUID):
        """This is the function for creating embeddings of file chunks.

        Args:
            data (dict): Data Payload
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID
            chunk_id (UUID): Chunk ID
        """
        new_embedding = Embeddings(**data.dict(), user_id = user_id, conversation_id = conversation_id, file_id = file_id, chunk_id = chunk_id)
        return self.save(new_embedding)

    def bulk_create_embeddings(self, embeddings : List[Embeddings]):
        """This is the function for creating embeddings of file chunks.

        Args:
            embeddings (List[Embeddings]): All Embeddings Possible

        Returns:
            List[Embeddings]: List of all Embeddings
        """
        self.session.add_all(embeddings)
        self.session.commit()
        for emb in embeddings:
            self.session.refresh(emb)
        return embeddings

    def get_embedding_by_id(self, id : UUID, user_id : UUID, conversation_id : UUID, file_id : UUID, chunk_id : UUID):
        """This is the function for fetching embedding by id.

        Args:
            id (UUID): Embedding ID
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID
            chunk_id (UUID): Chunck ID
        """
        emb = select(Embeddings).where(Embeddings.id == id, Embeddings.user_id == user_id, Embeddings.conversation_id == conversation_id, Embeddings.file_id == file_id, Embeddings.chunk_id == chunk_id)
        return self.session.exec(emb).first()

    def get_embeddings_by_chunk_id(self, user_id : UUID, conversation_id : UUID, file_id : UUID, chunk_id : UUID):
        """This is the function for fetching all embeddings of particular chunk.

        Args:
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID
            chunk_id (UUID): Chunk ID
        """
        emb = select(Embeddings).where(Embeddings.user_id == user_id, Embeddings.conversation_id == conversation_id, Embeddings.file_id == file_id, Embeddings.chunk_id == chunk_id)
        return self.session.exec(emb).all()

    def get_embeddings_by_file_id(self, user_id : UUID, conversation_id : UUID, file_id : UUID):
        """This is the function for fetching all the embeddings of particular file.

        Args:
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID
        """
        emb = select(Embeddings).where(Embeddings.user_id == user_id, Embeddings.conversation_id == conversation_id, Embeddings.file_id == file_id)
        return self.session.exec(emb).all()

    def get_embeddings_by_conversation_id(self, user_id : UUID, conversation_id : UUID):
        """This is the function for fetching all the embeddings of particular file.

        Args:
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
        """
        emb = select(Embeddings).where(Embeddings.user_id == user_id, Embeddings.conversation_id == conversation_id)
        return self.session.exec(emb).all()

    def delete_embedding(self, id : UUID, user_id : UUID, conversation_id : UUID, file_id : UUID, chunk_id : UUID):
        """This is the function for deleting embedding by id.

        Args:
            id (UUID): Embedding ID
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID
            chunk_id (UUID): Chunck ID
        """
        emb = select(Embeddings).where(Embeddings.id == id, Embeddings.user_id == user_id, Embeddings.conversation_id == conversation_id, Embeddings.file_id == file_id, Embeddings.chunk_id == chunk_id)
        return self.delete(emb)

    def delete_all_embeddings_of_a_chunk(self, user_id : UUID, conversation_id : UUID, file_id : UUID, chunk_id : UUID):
        """This is the function for deleting all the embeddings corresponding to particular Chunk.

        Args:
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID
            chunk_id (UUID): Chunk ID

        Returns:
            Count: Count of embeddings deleted
        """
        embeddings = self.get_embeddings_by_chunk_id(user_id, conversation_id, file_id, chunk_id)
        count = len(embeddings)

        for emb in embeddings:
            self.session.delete(emb)

        self.session.commit()
        return count
