from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from backend.app.core.config import settings

# Class for JWT Token Creation and Verification
class JWTManager:
    """
    Security class for creating, decoding, and verifying JWT tokens.

    This class provides static helper methods to:
    - Generate JWT access tokens with expiration.
    - Decode a JWT token and return its payload.
    - Validate and verify a token, returning `None` when invalid or expired.

    It uses the application's JWT settings such as:
    - `JWT_SECRET_KEY`
    - `JWT_ALGORITHM`
    - `JWT_ACCESS_TOKEN_EXPIRE_MINUTES`
    """

    # Static method to create JWT Token
    @staticmethod
    def create_jwt_token(data : dict):
        """
        This is the static method for creating a JWT token with expiration.

        Args:
            data (dict): The payload to encode into the JWT token.

        Returns:
            str: The encoded JWT token as a string.
        """
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": int(expire.timestamp())})
        return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm = settings.JWT_ALGORITHM)

    # Static method to decode JWT Token
    @staticmethod
    def decode_jwt_token(token: str) -> dict:
        """
        This is the static method for decoding a JWT token.

        Args:
            token (str): The JWT token to decode.

        Returns:
            dict: The decoded payload from the JWT token.
        """
        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM],
                options={"verify_exp": True},
            )
            return payload
        except JWTError as exc:
            raise


    # Static method to verify JWT Token
    @staticmethod
    def verify_jwt_token(token : str):
        """
        This is the static method for verifying a JWT token.

        Args:
            token (str): The JWT token to verify.

        Returns:
            dict | None: The decoded payload if valid, otherwise None.
        """
        try:
            return JWTManager.decode_jwt_token(token)
        except JWTError:
            return None
