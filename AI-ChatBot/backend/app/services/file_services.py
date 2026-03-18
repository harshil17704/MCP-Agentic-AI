from fastapi import UploadFile
from uuid import UUID
from typing import List

from backend.app.services.base_services import BaseService
from backend.app.repository.file_query import FilesQuery
from backend.app.repository.file_processing_job_query import FileProcessingJobQuery
from backend.app.models.file_processing_job import FileProcessingJob, JobStatusEnum
from backend.app.models.files import Files, FileStatusEnum
from backend.app.core.utils.validators import validate_file_count, validate_file_extension, validate_file_size
from backend.app.core.storage.local_storage import LocalStorage
from backend.app.dependencies.file_dependencies import get_file_extension, generate_checksum, generate_safe_filename
from backend.app.schemas.files import FileCreate
from backend.app.schemas.file_processing_job import FileProcessingJobCreate


class FileServices(BaseService):
    """
    Service Class for handling files-related operations.

    Args:
        BaseService : Base service class for common functionality.
    """

    def __init__(self, session):
        self.session = session
        self.file_queries = FilesQuery(session)
        self.file_processing_job_queries = FileProcessingJobQuery(session)

    def get_files_by_conversation(self, user_id : UUID, conversation_id : UUID):
        """This is the function used to fetch the files created filtered by conversation ID.

        Args:
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
        """
        files = self.file_queries.get_list_of_files(user_id, conversation_id)
        return self.ok(message = "List of Files fetched successfully", data = files)


    def _reuse_existing_file(
        self, existing_file: Files, conversation_id: UUID) -> Files:
        """
        This is the function used for handling duplicate metadata for new conversation but reuse chunks & embeddings.

        Args:
            existing_file (Files): File Object
            conversation_id (UUID): Conversation ID

        Returns:
            Files: File Object
        """

        reused_file_payload = FileCreate(
            filename=existing_file.filename,
            stored_filename=existing_file.stored_filename,
            extension=existing_file.extension,
            mime_type=existing_file.mime_type,
            size=existing_file.size,
            storage_path=existing_file.storage_path,
            checksum=existing_file.checksum,
            status=existing_file.status,
            num_chunks=existing_file.num_chunks,
            processed_at=existing_file.processed_at,
            parent_message_id=existing_file.parent_message_id
        )

        reused_file = self.file_queries.create_file(
            data=reused_file_payload,
            user_id=existing_file.user_id,
            conversation_id=conversation_id
        )

        return reused_file

    async def upload_files(self, files : List[UploadFile], user_id : UUID, conversation_id : UUID, parent_message_id: UUID):
        """
        This is the function usef to upload files into the conversation (i.e. User-Assistant Chat)

        Args:
            files (List[UploadFile]): Uploaded Files
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            parent_message_id (UUID): Parent Message ID
        """
        validate_file_count(files)

        uploaded_files : List[Files] = []

        for file in files:
            # Validate the Allowed Extention files
            validate_file_extension(file.filename)

            # Validate that the file should not exceed than 7 MB
            size = validate_file_size(file)

            # Generate File Checksum
            checksum = await generate_checksum(file)

            # Check for the duplicate file upload -> Reuse old stored file metadata
            existing_file = self.file_queries.get_file_by_checksum(checksum, user_id, conversation_id)

            if existing_file:
                # Reuse existing file record but link to new conversation
                reused_file = self._reuse_existing_file(existing_file = existing_file, conversation_id = conversation_id)
                uploaded_files.append(reused_file)
                continue

            stored_name = generate_safe_filename(file.filename)
            storage_path = await LocalStorage.save_file(user_id = user_id, conversation_id = conversation_id, file = file, stored_name = stored_name)

            new_file = FileCreate(
                filename=file.filename,
                stored_filename=stored_name,
                extension=get_file_extension(file.filename),
                mime_type=file.content_type,
                size=size,
                storage_path=storage_path,
                checksum=checksum,
                status=FileStatusEnum.uploaded,
                num_chunks=0,
                parent_message_id=parent_message_id
            )
            created_file = self.file_queries.create_file(new_file, user_id, conversation_id)

            # Create File Processing Job
            job = FileProcessingJob(
                status=JobStatusEnum.queued,
                step="ingestion"
            )
            created_job = self.file_processing_job_queries.create_job(job, user_id , conversation_id , created_file.id)

            uploaded_files.append(created_file)


        return self.ok(message = "Files Uploaded Successfully", data = uploaded_files)
