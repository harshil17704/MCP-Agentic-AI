from fastapi import Depends
from sqlmodel import Session
from fastapi.security import OAuth2PasswordRequestForm

from backend.app.api.v1.base_router import create_base_router
from backend.app.dependencies.db_dependencies import get_session
from backend.app.services.auth_services import AuthServices
from backend.app.schemas.user import UserCreate

router = create_base_router(prefix="/auth", tags=["Authentication"])

# Endpoint for User Registration
@router.post("/register")
def register_user(data : UserCreate, session : Session = Depends(get_session)):
    """
    This is the function for registering a user

    Args:
        data (UserCreate): Payload for registering a user
        session (Session, optional): Database session. Defaults to Depends(get_session).

    Returns:
        User: User object
    """
    auth_services = AuthServices(session)
    return auth_services.register_user(data)

# Endpoint for User Login
@router.post("/login")
def login_user(data : OAuth2PasswordRequestForm = Depends(), session : Session = Depends(get_session)):
    """
    This is the function for logging in a user

    Args:
        data (OAuth2PasswordRequestForm, optional): Payload for logging in a user. Defaults to Depends(OAuth2PasswordRequestForm).
        session (Session, optional): Database session. Defaults to Depends(get_session).

    Returns:
        User: User object
    """
    auth_services = AuthServices(session)
    return auth_services.login_user(data)
