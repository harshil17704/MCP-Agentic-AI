from fastapi import Depends
from fastapi.responses import StreamingResponse
from sqlmodel import Session
from typing import Optional
from backend.app.dependencies.auth_dependencies import get_current_user
from backend.app.dependencies.db_dependencies import get_session
from backend.app.api.v1.base_router import create_base_router
from backend.app.services.streaming_services import StreamingServices
from backend.app.models.user import User
from backend.app.schemas.retrieval import StreamRequest

router = create_base_router(prefix="/stream", tags=["Streaming"])

@router.post("/{conversation_id}")
def stream_conversation(conversation_id : str,  payload: StreamRequest, user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """This is the function for rendering the stream of messages.

    Args:
        id (str): Conversation ID
        user (User, optional): User Object. Defaults to Depends(get_current_user).
        session (Session, optional): Database Session. Defaults to Depends(get_session).
    """
    print("STREAM ENDPOINT HIT")

    streaming_services = StreamingServices(session)

    generator = streaming_services.stream_response(
        conversation_id=conversation_id,
        user_id=user.id,
        user_input=payload.message,
        parent_message_id=payload.parent_message_id
    )

    return StreamingResponse(
        generator,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
