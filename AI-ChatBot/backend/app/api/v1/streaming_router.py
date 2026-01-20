from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlmodel import Session

from backend.app.dependencies.auth_dependencies import get_current_user
from backend.app.dependencies.db_dependencies import get_session
from backend.app.api.v1.base_router import create_base_router
from backend.app.services.streaming_services import StreamingServices
from backend.app.models.user import User

router = APIRouter(prefix="/stream", tags=["Streaming"])

@router.get("/{conversation_id}")
def stream_conversation(conversation_id : str, user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """This is the function for rendering the stream of messages.

    Args:
        id (str): Conversation ID
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """

    streaming_services = StreamingServices(session)

    generator = streaming_services.stream_response(conversation_id, user.id)

    return StreamingResponse(generator, media_type="text/event-stream")
