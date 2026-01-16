from fastapi import Depends
from sqlmodel import Session

from backend.app.api.v1.base_router import create_base_router
from backend.app.dependencies.auth_dependencies import get_current_user
from backend.app.dependencies.db_dependencies import get_session
from backend.app.services.user_services import UserService
from backend.app.models.user import User

router = create_base_router(prefix="/user", tags=["User"])

# Endpoint for User Profile
@router.get("/me")
def get_me(user : User = Depends(get_current_user), session : Session = Depends(get_session)):
    """
    This is the function for getting a user's profile

    Args:
        user (User, optional): User object. Defaults to Depends(get_current_user).
        session (Session, optional): Database session. Defaults to Depends(get_session).

    Returns:
        User: User object
    """
    user_services = UserService(session)
    return user_services.get_me(user)
