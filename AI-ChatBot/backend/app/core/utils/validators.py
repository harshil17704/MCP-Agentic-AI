from backend.app.core.security.jwt_manager import JWTManager
from jose import JWTError

# Function to validate token
def validate_token(token: str) -> bool:
    """
    This is the function for validating the JWT Token.

    Args:
        token (str): The JWT token to validate.

    Returns:
        bool: True if the token is valid, False otherwise.
    """
    if not token:
        return False
    if token.lower().startswith("Bearer "):
        token = token.split(" ",1)[1].strip()
    try:
        payload = JWTManager.verify_jwt_token(token)
        return payload is not None
    except JWTError:
        return False
