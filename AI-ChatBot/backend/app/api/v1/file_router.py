from fastapi import Depends, UploadFile, File, BackgroundTasks
from sqlmodel import Session
from typing import List
from uuid import UUID
import asyncio, logging
from backend.app.api.v1.base_router import create_base_router
from backend.app.dependencies.auth_dependencies import get_current_user
from backend.app.dependencies.db_dependencies import get_session
from backend.app.services.file_services import FileServices
from backend.app.models.user import User
from backend.app.core.worker.file_processing_worker import FileProcessingWorker

router = create_base_router(prefix = "/files", tags = ["Files"])


# def process_file_background(
#     file_id: UUID,
#     user_id: UUID,
#     conversation_id: UUID
# ):
#     """
#     This is the function that will be executed in the background.
#     It will call the worker.
#     """
#     # Worker logic will be wired next
#     session: Session = next(get_session())

#     try:
#         worker = FileProcessingWorker(session)

#         # Run async worker in event loop
#         asyncio.run(worker.process_file(file_id, user_id, conversation_id))

#     finally:
#         session.close()

def process_file_background(
    file_id: UUID,
    user_id: UUID,
    conversation_id: UUID
):
    logging.info(f"[BG] Starting background ingestion for file_id={file_id}")

    session: Session = next(get_session())

    try:
        worker = FileProcessingWorker(session)
        asyncio.run(worker.process_file(file_id, user_id, conversation_id))
        logging.info(f"[BG] Completed ingestion for file_id={file_id}")

    except Exception as e:
        logging.error(f"[BG] Failed ingestion for file_id={file_id}: {str(e)}")

    finally:
        session.close()


# Endpoint for creating New Conversation
@router.post("/{conversation_id}/upload")
async def upload_files(conversation_id : str, background_tasks : BackgroundTasks, files : List[UploadFile] = File(...), user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """This is the function for uploading file to chat.

    Args:
        conversation_id (str): Conversation ID
        files (List[UploadFile], optional): List of Uploaded Files.
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).

    Returns:
        Files : Uploaded Files
    """
    file_services = FileServices(session)
    result = await file_services.upload_files(files, user.id, conversation_id)
    uploaded_files = result["data"]

    for file in uploaded_files:
        background_tasks.add_task(process_file_background, file.id, user.id, conversation_id)
    return uploaded_files
