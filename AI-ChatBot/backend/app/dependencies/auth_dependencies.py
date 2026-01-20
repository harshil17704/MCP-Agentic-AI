from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from backend.app.models.user import User
from backend.app.dependencies.db_dependencies import get_session
from backend.app.core.security.jwt_manager import JWTManager
from backend.app.core.utils.validators import validate_token
from backend.app.core.exceptions import AppException

# OAuth2 scheme for token extraction
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Dependency to get current user
def get_current_user(token : str = Depends(oauth2_scheme), session : Session = Depends(get_session)) -> User:
    """
    This is the function that retrieves the current user based on the provided token and session.

    Args:
        token (str, optional): OAuth2 token. Defaults to Depends(oauth2_scheme).
        session (Session, optional): Database session. Defaults to Depends(get_session).

    Raises:
        AppException: Exception raised for unauthorized access or user not found.

    Returns:
        User: The current user object.
    """

    # Validate the token
    if not validate_token(token):
        raise AppException(
            status_code=401,
            message="Unauthorized access - invalid token",
            data=None
        )

    # Decode the token to get user information
    payload = JWTManager.verify_jwt_token(token)
    user_id = payload.get("sub")
    if not user_id:
        raise AppException(
            status_code=401,
            message="Unauthorized access - invalid token",
            data=None
        )

    # Fetch the user from the database
    user = session.get(User, user_id)
    if not user:
        raise AppException(
            status_code=404,
            message="User not found",
            data=None
        )

    return user
