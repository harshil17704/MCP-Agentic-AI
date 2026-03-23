from fastapi import Depends
from sqlmodel import Session

from backend.app.api.v1.base_router import create_base_router
from backend.app.core.runtime import AppResources, get_app_resources
from backend.app.dependencies.auth_dependencies import get_current_user
from backend.app.dependencies.db_dependencies import get_session
from backend.app.models.user import User
from backend.app.schemas.agent import AgentQueryRequest
from backend.app.services.agent_services import AgentServices


router = create_base_router(prefix="/agent", tags=["Agent"])


@router.post("/query")
async def query_agent(
    payload: AgentQueryRequest,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    resources: AppResources = Depends(get_app_resources),
) -> dict:
    """
    Route a query to the best matching agent.

    Args:
        payload (AgentQueryRequest): Query and context payload.
        user (User, optional): Current user. Defaults to Depends(get_current_user).
        session (Session, optional): Database session. Defaults to Depends(get_session).
        resources (AppResources, optional): Shared resources. Defaults to Depends(get_app_resources).

    Returns:
        dict: Standard API response with selected agent and output.
    """
    agent_services = AgentServices(session=session, resources=resources)
    return await agent_services.query_agent(payload=payload, user_id=user.id)
