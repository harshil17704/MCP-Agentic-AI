from fastapi import Depends
from sqlmodel import Session, select
from typing import Optional

import traceback

from backend.app.core.exceptions import AppException
from backend.app.api.v1.base_router import create_base_router
from backend.app.dependencies.auth_dependencies import get_current_user
from backend.app.dependencies.db_dependencies import get_session
from backend.app.services.conversation_services import ConversationServices
from backend.app.models.user import User
from backend.app.schemas.conversations import ConversationCreate, ConversationUpdate
from backend.app.services.export_conversation_services import ExportConversationServices
from backend.app.services.import_conversation_services import ImportConversationServices
from backend.app.services.file_generattion_services import FileGenerationServices
from backend.app.models.files import Files, FileStatusEnum
from backend.app.core.runtime import AppResources, get_app_resources

router = create_base_router(prefix="/conversation", tags=["Conversation"])


# Endpoint for creating New Conversation
@router.post("/")
def create_conversation(data : ConversationCreate, user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """This is the function for creating new conversation.

    Args:
        data (ConversationCreate): Payload for creating new conversation.
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).

    Returns:
        Conversation : Conversation Object
    """

    conversation_services = ConversationServices(session)
    return conversation_services.create_conversation(data, user)

# Endpoint for getting list of Conversation
@router.get("/")
def get_list_of_conversations(title : Optional[str] = None, user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """
    This is the function for fetching the list of conversations.

    Args:
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """
    conversation_services = ConversationServices(session)

    return conversation_services.get_list_of_conversations(user, title)

# Endpoint for getting Conversation by ID
@router.get("/{id}")
async def get_conversation_by_id(id : str, user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """
    This is the function for fetching conversation by ID.

    Args:
        id (str): Conversation ID
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """
    conversation_services = ConversationServices(session)
    return await conversation_services.get_conversation_by_id(id, user.id)

# Endpoint for updating the conversation
@router.put("/{id}")
def update_conversation(id : str, data : ConversationUpdate, user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """This is the function for updating the Conversation.

    Args:
        id (str): Conversation ID
        data (ConversationUpdate): Updated Conversation Payload
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """
    conversation_services = ConversationServices(session)
    return conversation_services.update_conversation(data, id, user)

# Endpoint for deleting Conversation
@router.delete("/{id}")
def delete_conversation(id: str, user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """This is the function for deleting the conversation.

    Args:
        id (str): Conversation ID
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """

    conversation_services = ConversationServices(session)
    return conversation_services.delete_conversation(id, user)

# Endpoint for exporting the conversation
@router.get("/{conversation_id}/export")
async def export_conversation(conversation_id: str, user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """This is the function for exporting a conversation.

    Args:
        conversation_id (str): Conversation ID
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """
    export_conversation_services = ExportConversationServices(session)
    return await export_conversation_services.export_conversation(conversation_id, user.id)

# Endpoint for importing conversation
@router.post("/import")
async def import_conversation(payload: dict, user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """This is the function for importing a conversation.

    Args:
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """
    service = ImportConversationServices(session)
    return await service.import_conversation(payload, user.id)

# Endpoint for file generation
@router.post("/{conversation_id}/files/generate")
async def generate_file(conversation_id: str, payload: dict,parent_message_id: Optional[str] = None, user : User = Depends(get_current_user), session : Session = Depends(get_session), resources: AppResources = Depends(get_app_resources)):
    """This is the function used for generating file.

    Args:
        conversation_id (str): Conversation ID
        payload (dict): Data Payload
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Databse Session. Defaults to Depends(get_session).

    """
    if "prompt" not in payload:
        raise AppException(status_code=400, message="Prompt is required")

    file_generation_services = FileGenerationServices(
        session,
        llm_client=resources.llm_client,
    )

    try:
        result = await file_generation_services.generate_file(conversation_id = conversation_id, user_id = user.id, user_prompt = payload["prompt"], parent_message_id = parent_message_id)
        return result

    except Exception as e:
        traceback.print_exc()
        raise AppException(status_code=500, message=str(e))

@router.get("/{conversation_id}/files/status")
def get_file_status(
    conversation_id: str,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """
    This is the function used for fetching the file processing status for a conversation.

    Args:
        conversation_id (str): Conversation ID
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """

    files = session.exec(
        select(Files).where(
            Files.conversation_id == conversation_id,
            Files.user_id == user.id
        )
    ).all()

    if not files:
        return {
            "ready": True,
            "failed": False,
            "processing": False,
            "files": [],
        }

    statuses = [f.status for f in files]

    return {
        "ready": all(status == FileStatusEnum.ready for status in statuses),
        "failed": any(status == FileStatusEnum.failed for status in statuses),
        "processing": any(
            status in (FileStatusEnum.uploaded, FileStatusEnum.processing)
            for status in statuses
        ),
        "files": [
            {"file_id": f.id, "status": f.status}
            for f in files
        ]
    }
