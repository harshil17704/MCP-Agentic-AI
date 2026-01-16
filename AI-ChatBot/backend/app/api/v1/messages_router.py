from fastapi import Depends
from sqlmodel import Session
from typing import Optional

from backend.app.api.v1.base_router import create_base_router
from backend.app.dependencies.auth_dependencies import get_current_user
from backend.app.dependencies.db_dependencies import get_session
from backend.app.dependencies.conversation_dependencies import get_current_conversation
from backend.app.services.messages_services import MessageServices
from backend.app.models.user import User
from backend.app.models.conversation import Conversation
from backend.app.schemas.messages import UserMessageCreate, UserMessageUpdate, AssistantMessageCreate, AssistantMessageUpdate

router = create_base_router(prefix="/message", tags=["Message"])

# Endpoint for creating message
@router.post("/{id}/send")
def send_message(id: str, data : UserMessageCreate, user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """This is the function for creating a new message.

    Args:
        data (UserMessageCreate): Payload - User Message
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        conversation (Conversation, optional): Conversation Object. Defaults to Depends(get_current_conversation).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """
    message_services = MessageServices(session)
    return message_services.send_message(id, data, user)

# Endpoint for getting chat history
@router.get("/{conversation_id}/user/{user_id}")
def get_chat(conversation_id : str, user_id : str, conversation : Conversation = Depends(get_current_conversation), user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """This is the function for getting full user-assistant chat

    Args:
        conversation_id (str): Conversation ID
        user_id (str): User ID
        conversation (Conversation, optional): Conversation Object. Defaults to Depends(get_current_conversation).
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """
    message_services = MessageServices(session)
    return message_services.get_messages(conversation_id,user_id)
