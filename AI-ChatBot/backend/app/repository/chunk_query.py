from backend.app.repository.base_query import BaseQuery
from backend.app.models.chunks import Chunks
from sqlmodel import select
from uuid import UUID
from datetime import datetime
from typing import List

class ChunkQuery(BaseQuery):
    """
    Query class for handling file content chunking.

    Args:
        BaseQuery : Base Query class for common database operations.
    """
    def __init__(self, session):
        super().__init__(session)

    def create_chunk(self, data, user_id : UUID, conversation_id : UUID, file_id : UUID):
        """This is the function used for creating Chunks for a file.

        Args:
            data (dict): Payload
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID

        Returns:
            Chunks : Chunk Object
        """
        new_chunk = Chunks(**data.dict(), user_id = user_id, conversation_id = conversation_id, file_id = file_id)
        return self.save(new_chunk)

    def bulk_create_chunks(self, chunks: List[Chunks]) -> List[Chunks]:
        """This is the function for creating chunks together.

        Args:
            chunks (List[Chunks]): All Chunks Possible

        Returns:
            List[Chunks]: List of all Chunks
        """
        self.session.add_all(chunks)
        self.session.commit()

        for chunk in chunks:
            self.session.refresh(chunk)

        return chunks

    def get_chunk_by_id(self, id : UUID, user_id : UUID, conversation_id : UUID, file_id : UUID):
        """This is the function for fetching chunks using its ID.

        Args:
            id (UUID): Chunk ID
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID
        """
        chunk = select(Chunks).where(Chunks.id == id, Chunks.user_id == user_id, Chunks.conversation_id == conversation_id, Chunks.file_id == file_id)
        return self.session.exec(chunk).first()

    def get_chunks_by_file_id(self, user_id : UUID, conversation_id : UUID, file_id : UUID):
        """This is the function for fetching all the chunks of particular file.

        Args:
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID
        """
        chunks = select(Chunks).where(Chunks.user_id == user_id, Chunks.conversation_id == conversation_id, Chunks.file_id == file_id)
        return self.session.exec(chunks).all()

    def get_chunks_by_conversation_id(self, user_id : UUID, conversation_id : UUID):
        """This is the function for fetching all the chunks of particular conversation.

        Args:
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
        """
        chunks = select(Chunks).where(Chunks.user_id == user_id, Chunks.conversation_id == conversation_id)
        return self.session.exec(chunks).all()

    def delete_chunk(self, id : UUID, user_id : UUID, conversation_id : UUID, file_id : UUID):
        """This is the function for deleting a chunk using its ID.

        Args:
            id (UUID): Chunk ID
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID
        """
        chunk = self.get_chunk_by_id(id, user_id, conversation_id, file_id)
        return self.delete(chunk)

    def delete_all_chunks_of_a_file(self, user_id : UUID, conversation_id : UUID, file_id : UUID):
        """This is the function for deleting all the chunks of particular file.

        Args:
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID

        Returns:
            count : Count of Chunks deleted
        """
        chunks = self.get_chunks_by_file_id(user_id, conversation_id, file_id)
        count = len(chunks)

        for chunk in chunks:
            self.session.delete(chunk)

        self.session.commit()
        return count
