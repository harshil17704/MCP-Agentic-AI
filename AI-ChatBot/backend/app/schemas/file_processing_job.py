from typing import Optional
from datetime import datetime
from uuid import UUID
from sqlmodel import SQLModel
from backend.app.models.file_processing_job import JobStatusEnum


# Create File Processing Job

class FileProcessingJobCreate(SQLModel):
    status: Optional[JobStatusEnum] = None
    step: str
    ended_at: Optional[datetime] = None

# Update File Processing Job

class FileProcessingJobStatusUpdate(SQLModel):
    status: JobStatusEnum


class FileProcessingJobStepUpdate(SQLModel):
    step: str


class FileProcessingJobEndUpdate(SQLModel):
    ended_at: datetime
