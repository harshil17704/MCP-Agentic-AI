# from fastapi import Depends
# from fastapi.security import OAuth2PasswordBearer
# from sqlalchemy.orm import Session

# from backend.app.models.user import User
# from backend.app.dependencies.db_dependencies import get_session
# from backend.app.core.security.jwt_manager import JWTManager
# from backend.app.core.utils.validators import validate_token
# from backend.app.core.exceptions import AppException

# # OAuth2 scheme for token extraction
# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# # Dependency to get current user
# def get_current_user(token : str = Depends(oauth2_scheme), session : Session = Depends(get_session)) -> User:
#     """
#     This is the function that retrieves the current user based on the provided token and session.

#     Args:
#         token (str, optional): OAuth2 token. Defaults to Depends(oauth2_scheme).
#         session (Session, optional): Database session. Defaults to Depends(get_session).

#     Raises:
#         AppException: Exception raised for unauthorized access or user not found.

#     Returns:
#         User: The current user object.
#     """

#     # Validate the token
#     if not validate_token(token):
#         raise AppException(
#             status_code=401,
#             message="Unauthorized access - invalid token",
#             data=None
#         )

#     # Decode the token to get user information
#     payload = JWTManager.verify_jwt_token(token)
#     user_id = payload.get("sub")
#     if not user_id:
#         raise AppException(
#             status_code=401,
#             message="Unauthorized access - invalid token",
#             data=None
#         )

#     # Fetch the user from the database
#     user = session.get(User, user_id)
#     if not user:
#         raise AppException(
#             status_code=404,
#             message="User not found",
#             data=None
#         )

#     return user

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from backend.app.models.user import User
from backend.app.dependencies.db_dependencies import get_session
from backend.app.core.security.jwt_manager import JWTManager
from backend.app.core.utils.validators import validate_token
from backend.app.core.exceptions import AppException


def get_current_user(
    request: Request,
    session: Session = Depends(get_session)
) -> User:
    """
    Supports BOTH:
    - Authorization: Bearer <token> (fetch)
    - access_token cookie (SSE)
    """

    # 1️⃣ Try Authorization header (normal APIs)
    auth_header = request.headers.get("Authorization")
    token = None

    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.replace("Bearer ", "")

    # 2️⃣ Fallback to HttpOnly cookie (SSE)
    if not token:
        token = request.cookies.get("access_token")

    # 3️⃣ Still no token → unauthorized
    if not token or not validate_token(token):
        raise AppException(
            status_code=401,
            message="Unauthorized access - invalid or missing token",
            data=None
        )

    # 4️⃣ Decode JWT
    payload = JWTManager.verify_jwt_token(token)
    user_id = payload.get("sub")

    if not user_id:
        raise AppException(
            status_code=401,
            message="Unauthorized access - invalid token payload",
            data=None
        )

    # 5️⃣ Load user
    user = session.get(User, user_id)
    if not user:
        raise AppException(
            status_code=404,
            message="User not found",
            data=None
        )

    return user
