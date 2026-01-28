from uuid import UUID
import logging
from backend.app.services.ingestion_services import IngestionService
from backend.app.repository.file_query import FilesQuery
from backend.app.repository.chunk_query import ChunkQuery
from backend.app.repository.embedding_query import EmbeddingQuery
from backend.app.repository.file_processing_job_query import FileProcessingJobQuery
from backend.app.models.files import FileStatusEnum
from backend.app.models.file_processing_job import JobStatusEnum
from backend.app.parser.parser_registry import ParserRegistry
from backend.app.chunker.overlap_chunker import OverlapChunker
from backend.app.core.vector.store.chroma_store import ChromaVectorStore
from backend.app.core.embeddings.sentence_transformer_embedding import SentenceTransformerEmbedding

class FileProcessingWorker:
    """
    Background worker that processes uploaded files.
    This should be called using FastAPI BackgroundTasks.
    """

    def __init__(self, session):
        self.session = session

        self.file_queries = FilesQuery(session)
        self.chunk_queries = ChunkQuery(session)
        self.embedding_queries = EmbeddingQuery(session)
        self.file_processing_job_queries = FileProcessingJobQuery(session)

        self.parser_registry = ParserRegistry()
        self.chunker = OverlapChunker()
        self.embedding = SentenceTransformerEmbedding()
        self.vector_store = ChromaVectorStore()

        self.ingestion_service = IngestionService(
            file_queries = self.file_queries,
            chunk_queries = self.chunk_queries,
            embedding_queries = self.embedding_queries,
            parser_registry = self.parser_registry,
            chunker = self.chunker,
            embedding = self.embedding,
            vector_store = self.vector_store,
        )

    # async def process_file(self, file_id: UUID, user_id : UUID, conversation_id : UUID):
    #     """
    #     Orchestrates the full ingestion pipeline for a file.
    #     """

    #     try:
    #         # Mark file as processing
    #         self.file_queries.update_file_status(FileStatusEnum.processing, file_id, user_id, conversation_id)

    #         # Mark job as running
    #         jobs = self.file_processing_job_queries.get_job_by_file_id(file_id, user_id, conversation_id)
    #         job = None

    #         if jobs:
    #             job = jobs[-1]
    #             self.file_processing_job_queries.update_job_status(JobStatusEnum.running, job.id, user_id, conversation_id, file_id)

    #         # Run ingestion
    #         await self.ingestion_service.ingest_file(file_id, user_id, conversation_id)

    #         # Mark file as ready
    #         self.file_queries.update_file_status(FileStatusEnum.ready, file_id, user_id, conversation_id)

    #         # Mark job as done
    #         if job:
    #             self.file_processing_job_queries.update_job_status(JobStatusEnum.done, job.id, user_id, conversation_id, file_id)

    #     except Exception as e:
    #         # In future: add retry / failure logic
    #         raise e
    async def process_file(self, file_id: UUID, user_id: UUID, conversation_id: UUID):
        try:
            logging.info(f"[Worker] Starting ingestion for file_id={file_id}")

            self.file_queries.update_file_status(
                FileStatusEnum.processing, file_id, user_id, conversation_id
            )
            logging.info(f"[Worker] File marked as processing")

            jobs = self.file_processing_job_queries.get_job_by_file_id(
                file_id, user_id, conversation_id
            )

            job = None
            if jobs:
                job = jobs[-1]
                self.file_processing_job_queries.update_job_status(
                    JobStatusEnum.running, job.id, user_id, conversation_id, file_id
                )
                logging.info(f"[Worker] Job marked as running: {job.id}")

            logging.info(f"[Worker] Calling ingestion service")
            await self.ingestion_service.ingest_file(file_id, user_id, conversation_id)

            self.file_queries.update_file_status(
                FileStatusEnum.ready, file_id, user_id, conversation_id
            )
            logging.info(f"[Worker] File marked as ready")

            if job:
                self.file_processing_job_queries.update_job_status(
                    JobStatusEnum.done, job.id, user_id, conversation_id, file_id
                )
                logging.info(f"[Worker] Job marked as done: {job.id}")

            logging.info(f"[Worker] Ingestion completed for file_id={file_id}")

        except Exception as e:
            logging.error(f"[Worker] Failed for file_id={file_id}: {str(e)}")
            raise
