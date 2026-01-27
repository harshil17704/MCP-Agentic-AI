from uuid import UUID
from typing import List
from datetime import datetime, timezone

from backend.app.core.config import settings
from backend.app.services.base_services import BaseService
from backend.app.models.chunks import Chunks
from backend.app.models.embeddings import Embeddings
from backend.app.repository.file_query import FilesQuery
from backend.app.repository.chunk_query import ChunkQuery
from backend.app.repository.embedding_query import EmbeddingQuery
from backend.app.repository.file_processing_job_query import FileProcessingJobQuery
from backend.app.parser.parser_registry import ParserRegistry
from backend.app.chunker.base_chunker import BaseChunker
from backend.app.core.vector.store.base_vector_store import BaseVectorStore
from backend.app.core.embeddings.base_embedding import BaseEmbedding
import re


class IngestionService(BaseService):
    """
    Service class used for orchestrating the ingestion of a file into the AI system.
    """

    def __init__(self, file_queries : FilesQuery, chunk_queries : ChunkQuery, embedding_queries : EmbeddingQuery, parser_registry : ParserRegistry, chunker : BaseChunker, embedding : BaseEmbedding, vector_store : BaseVectorStore):
        self.file_queries = file_queries
        self.chunk_queries = chunk_queries
        self.embedding_queries = embedding_queries
        self.parser_registry = parser_registry
        self.chunker = chunker
        self.embedding = embedding
        self.vector_store = vector_store

    def _normalize_text(self, text: str) -> str:
        text = re.sub(r"\n+", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    async def ingest_file(self, file_id : UUID,  user_id : UUID, conversation_id : UUID):
        """
        Full ingestion pipeline for a single file.
        """
        # 1. Load file metadata
        file = self.file_queries.get_file_by_id(file_id, user_id, conversation_id)
        if not file:
            self.not_found(message = "File Not Found")

        # 2. Select parser
        parser = self.parser_registry.get_parser(file.extension)

        # 3. Extract text
        raw_text = await parser.parse(file.storage_path)
        clean_text = self._normalize_text(raw_text)

        # 4. Chunk text
        chunks : List[str] = self.chunker.chunk(clean_text)

        # 5. Store chunks
        chunk_records = []
        for i, chunk_text in enumerate(chunks):
            chunk = Chunks(
                user_id = file.user_id,
                conversation_id = file.conversation_id,
                file_id = file.id,
                chunk_index = i,
                chunk_text = chunk_text,
                token_count = len(chunk_text.split())
            )
            chunk_records.append(chunk)

        saved_chunks = self.chunk_queries.bulk_create_chunks(chunk_records)

        # 6. Generate embeddings
        texts = [c.chunk_text for c in saved_chunks]
        vectors = await self.embedding.embed(texts)

        # 7. Store in vector DB
        chroma_ids = [str(chunk.id) for chunk in saved_chunks]
        metadatas = [
            {
                "file_id": str(file.id),
                "user_id": str(file.user_id),
                "conversation_id": str(file.conversation_id),
                "file_type": file.extension,
                "chunk_index": chunk.chunk_index,
            }
            for chunk in saved_chunks
        ]

        self.vector_store.add_vectors(
            ids=chroma_ids,
            vectors=vectors,
            documents=texts,
            metadatas=metadatas,
        )

        # 8. Save embedding metadata
        embedding_records = []
        for i, chunk in enumerate(saved_chunks):
            emb = Embeddings(
                user_id = file.user_id,
                conversation_id = file.conversation_id,
                file_id = file.id,
                chunk_id = chunk.id,
                vector_index = i,
                embedding_model = settings.EMBEDDING_MODEL,
                dimension = len(vectors[i]),
                created_at = datetime.now(timezone.utc),
            )
            embedding_records.append(emb)

        self.embedding_queries.bulk_create_embeddings(embedding_records)

        # 9. Update file record
        self.file_queries.update_number_of_chunks(len(saved_chunks), file.id, file.user_id, file.conversation_id)
        self.file_queries.update_processed_at(datetime.now(timezone.utc), file.id, file.user_id, file.conversation_id)
