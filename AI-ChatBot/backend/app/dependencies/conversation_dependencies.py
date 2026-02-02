from fastapi import Depends
from sqlalchemy.orm import Session
from uuid import UUID

from backend.app.models.user import User
from backend.app.core.exceptions import AppException
from backend.app.dependencies.db_dependencies import get_session
from backend.app.dependencies.auth_dependencies import get_current_user
from backend.app.repository.conversation_query import ConversationQuery

def get_current_conversation(conversation_id: UUID, user: User = Depends(get_current_user), session : Session = Depends(get_session)
):
    """This is the function for retrieving current conversation based on the current user.
    
    Args:
        conversation_id (UUID): _description_
        user (User, optional): _description_. Defaults to Depends(get_current_user).
        session (Session, optional): _description_. Defaults to Depends(get_session).

    Raises:
        AppException: _description_

    Returns:
        _type_: _description_
    """
    conversation = ConversationQuery(session).get_conversations_by_id(conversation_id, user.id)

    if not conversation:
        raise AppException(
            status_code=403,
            message="Conversation not found or access denied",
            data=None
        )

    return conversation
