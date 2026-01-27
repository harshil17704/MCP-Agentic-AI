from backend.app.repository.base_query import BaseQuery
from backend.app.models.file_processing_job import FileProcessingJob, JobStatusEnum
from sqlmodel import select
from uuid import UUID
from datetime import datetime
from typing import List

class FileProcessingJobQuery(BaseQuery):
    """
    Query class for handing file processing job.

    Args:
        BaseQuery : Base Query class for common database operations.
    """

    def __init__(self, session):
        super().__init__(session)

    def create_job(self, data, user_id : UUID, conversation_id : UUID, file_id : UUID):
        """This is the function used for creating a file processing job.

        Args:
            data (dict): Payload
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID

        Returns:
            FileProcessingJob: File Processing Job Object
        """

        new_job = FileProcessingJob(**data.dict(), user_id = user_id, conversation_id = conversation_id, file_id = file_id)
        return self.save(new_job)

    def get_job_by_id(self, id : UUID, user_id : UUID, conversation_id : UUID, file_id : UUID):
        """This is the function used for fetching file processing job by id.

        Args:
            id (UUID): File Processing Job by ID
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID

        Returns:
            FileProcessingJob: File Processing Job Object
        """
        stmt = select(FileProcessingJob).where(FileProcessingJob.id == id, FileProcessingJob.user_id == user_id, FileProcessingJob.conversation_id == conversation_id, FileProcessingJob.file_id == file_id)
        return self.session.exec(stmt).first()

    def get_job_by_file_id(self, file_id : UUID, user_id : UUID, conversation_id : UUID) -> List[FileProcessingJob]:
        """This is the function for fetching all the jobs corresponding to particular file.

        Args:
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID

        Returns:
            List[FileProcessingJob]: List of File Processing Job Object
        """
        stmt = select(FileProcessingJob).where(FileProcessingJob.user_id == user_id, FileProcessingJob.conversation_id == conversation_id, FileProcessingJob.file_id == file_id)
        return self.session.exec(stmt).all()

    def update_job_status(self, status : JobStatusEnum, id : UUID, user_id : UUID, conversation_id : UUID, file_id : UUID):
        """This is the function for updating status of File Processing Job

        Status:
            queued = "queued"
            running = "running"
            done = "done"

        Args:
            status (JobStatusEnum): Status
            id (UUID): File Processing Job ID
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID
        """
        job = self.get_job_by_id(id, user_id, conversation_id, file_id)

        return self.update(job, {"status": status})

    def update_job_step(self, step : str, id : UUID, user_id : UUID, conversation_id : UUID, file_id : UUID):
        """This is the function for updating File Processing Job steps.

        Args:
            step (str): Steps
            id (UUID): File Processing Job Step
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID
        """
        job = self.get_job_by_id(id, user_id, conversation_id, file_id)

        return self.update(job, {"step": step})

    def update_job_ended_at(self, ended_at : datetime, id : UUID, user_id : UUID, conversation_id : UUID, file_id : UUID):
        """This is the function used for updating File Processing Job ending time.

        Args:
            ended_at (datetime): End Time
            id (UUID): File Processing Job ID
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID
        """
        job = self.get_job_by_id(id, user_id, conversation_id, file_id)

        return self.update(job, {"ended_at": ended_at})

    def delete_job(self, id : UUID, user_id : UUID, conversation_id : UUID, file_id : UUID):
        """This is the function for deleting particular File Processing Job.

        Args:
            id (UUID): File Processing Job ID
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
            file_id (UUID): File ID
        """
        job = self.get_job_by_id(id, user_id, conversation_id, file_id)

        return self.delete(job)
