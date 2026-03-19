from fastapi import Depends, UploadFile, File, BackgroundTasks, status
from fastapi.responses import FileResponse
from sqlmodel import Session
from typing import List, Optional
from uuid import UUID
import asyncio, logging
import traceback
import mimetypes
import os
from backend.app.file_generation.mime_type import MIME_TYPES
from backend.app.core.exceptions import AppException
from backend.app.api.v1.base_router import create_base_router
from backend.app.dependencies.auth_dependencies import get_current_user
from backend.app.dependencies.db_dependencies import get_session
from backend.app.services.file_services import FileServices
from backend.app.repository.file_query import FilesQuery
from backend.app.models.user import User
from backend.app.models.files import Files, FileStatusEnum
from backend.app.core.worker.file_processing_worker import FileProcessingWorker
from backend.app.core.runtime import AppResources, get_app_resources

router = create_base_router(prefix = "/files", tags = ["Files"])

def process_file_background(
    file_id: UUID,
    user_id: UUID,
    conversation_id: UUID,
    resources: AppResources,
):
    """
    This is the background task function that processes the uploaded file without blocking the main thread. It initializes the FileProcessingWorker and runs the file processing logic.

    Args:
        file_id (UUID): File ID
        user_id (UUID): User ID
        conversation_id (UUID): Conversation ID
        resources (AppResources): Application resources containing dependencies like embedding and vector store.
    """
    logging.info(f"[BG] Starting background ingestion for file_id={file_id}")

    session: Session = next(get_session())

    try:
        worker = FileProcessingWorker(
            session=session,
            embedding=resources.embedding,
            vector_store=resources.vector_store,
        )
        asyncio.run(worker.process_file(file_id, user_id, conversation_id))
        logging.info(f"[BG] Completed ingestion for file_id={file_id}")

    except Exception as e:
        logging.error(f"[BG] Failed ingestion for file_id={file_id}: {str(e)}")

    finally:
        session.close()

# Endpoint for creating New Conversation
@router.post("/{conversation_id}/upload")
async def upload_files(conversation_id : str, background_tasks : BackgroundTasks, files : List[UploadFile] = File(...), parent_message_id: Optional[str] = None, user : User = Depends(get_current_user), session : Session = Depends(get_session), resources: AppResources = Depends(get_app_resources)):
    """This is the function for uploading file to chat.

    Args:
        conversation_id (str): Conversation ID
        files (List[UploadFile], optional): List of Uploaded Files.
        parent_message_id (str): Parent Message ID
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).

    Returns:
        Files : Uploaded Files
    """
    file_services = FileServices(session)
    result = await file_services.upload_files(files, user.id, conversation_id, parent_message_id)
    uploaded_files = result["data"]

    for file in uploaded_files:
        if file.status != FileStatusEnum.uploaded:
            continue
        background_tasks.add_task(
            process_file_background,
            file.id,
            user.id,
            conversation_id,
            resources,
        )
    return uploaded_files

# Endpoint for fetching files per conversation
@router.get("/{conversation_id}")
def get_files(conversation_id : str, user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """This is the function used for fetching the files list per conversation.

    Args:
        conversation_id (str): Conversation ID
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """
    file_services = FileServices(session)
    return file_services.get_files_by_conversation(user.id, conversation_id)


@router.get("/status/{file_id}")
def get_file_processing_status(
    file_id: str,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """
    This is the function used for fetching the file processing status for a conversation.

    Args:
        file_id (str): File ID
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """
    file = session.get(Files, file_id)

    if not file or file.user_id != user.id:
        raise AppException(
            status_code=status.HTTP_404_NOT_FOUND,
            message="File not found",
        )

    return {
        "file_id": file.id,
        "conversation_id": file.conversation_id,
        "status": file.status,
        "ready": file.status == FileStatusEnum.ready,
        "failed": file.status == FileStatusEnum.failed,
    }

# Endpoint for Previewing the Generated File
@router.get("/{conversation_id}/{file_id}/preview")
def preview_file(
    conversation_id: str,
    file_id: str,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """This is the function used for previewing the generated file.

    Args:
        conversation_id (str): Conversation ID
        file_id (str): File ID
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """
    file_queries = FilesQuery(session)
    file: Files = file_queries.get_file_by_id(file_id, user.id, conversation_id)

    if not file or file.user_id != user.id:
        raise AppException(
            status_code=status.HTTP_404_NOT_FOUND,
            message="File not found"
        )

    try:
        ext = os.path.splitext(file.filename)[1].lower()

        text_extensions = [
            ".txt", ".json", ".md", ".csv",
            ".py", ".js", ".html", ".css"
        ]

        if ext in text_extensions:
            with open(file.storage_path, "rb") as f:
                raw = f.read(5000)

            try:
                content = raw.decode("utf-8")
            except UnicodeDecodeError:
                content = raw.decode("cp1252", errors="ignore")

            return {
                "file_id": file.id,
                "filename": file.filename,
                "preview": content,
                "type": "text"
            }

        viewable_extensions = [".pdf", ".jpg", ".jpeg", ".png"]

        if ext in viewable_extensions:
            mime_type, _ = mimetypes.guess_type(file.filename)

            return FileResponse(
                path=file.storage_path,
                media_type=mime_type or "application/octet-stream",
                filename=file.filename
            )

        unsupported_preview = [
            ".docx", ".xlsx"
        ]

        if ext in unsupported_preview:
            return {
                "file_id": file.id,
                "filename": file.filename,
                "preview": f"Preview not supported for {ext} files. Please download.",
                "type": "unsupported"
            }

        return {
            "file_id": file.id,
            "filename": file.filename,
            "preview": "Preview not available for this file type.",
            "type": "unknown"
        }

    except Exception:
        traceback.print_exc()
        raise AppException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message="Failed to read file"
        )

# Endpoint for Downloading the Generated File
@router.get("/{conversation_id}/{file_id}/download")
def download_file(conversation_id : str, file_id : str, user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """This is the function for downloading the generated file.

    Args:
        convesation_id (str): Conversation ID
        file_id (str): File ID
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """
    file_queries = FilesQuery(session)
    file = file_queries.get_file_by_id(file_id, user.id, conversation_id)

    if not file or file.user_id != user.id:
        raise AppException(status_code=status.HTTP_404_NOT_FOUND, message="File not found")

    mime_type = MIME_TYPES.get(file.extension, "application/octet-stream")

    return FileResponse(
        path=file.storage_path,
        media_type=mime_type,
        filename=file.filename,
    )
