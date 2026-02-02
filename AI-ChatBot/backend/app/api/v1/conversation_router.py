from fastapi import Depends
from sqlmodel import Session
from typing import Optional

from backend.app.api.v1.base_router import create_base_router
from backend.app.dependencies.auth_dependencies import get_current_user
from backend.app.dependencies.db_dependencies import get_session
from backend.app.services.conversation_services import ConversationServices
from backend.app.models.user import User
from backend.app.schemas.conversations import ConversationCreate, ConversationUpdate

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
def get_conversation_by_id(id : str, user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """
    This is the function for fetching conversation by ID.

    Args:
        id (str): Conversation ID
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """
    conversation_services = ConversationServices(session)
    return conversation_services.get_conversation_by_id(id, user.id)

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
