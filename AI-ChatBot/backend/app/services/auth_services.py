from backend.app.services.base_services import BaseService
from backend.app.repository.auth_query import AuthQueries
from backend.app.core.security.password_hash import PasswordHash
from backend.app.core.security.jwt_manager import JWTManager

# Class for Auth Logic
class AuthServices(BaseService):
    """
    Service class for handling authentication-related operations.

    Args:
        BaseService: Base service class for common functionalities.
    """
    def __init__(self, session):
        """
        Initializes the AuthServices with a database session.

        Args:
            session: Database session
        """
        self.session = session
        self.auth_queries = AuthQueries(session)

    # Register User
    def register_user(self, data):
        """
        This is the function for registering a user.

        Args:
            data (payload): User registration data

        Returns:
            User: Created user object
        """
        user_exist = self.auth_queries.get_user_by_username(data.username)
        if user_exist:
            return self.forbidden(message="User Already Exists")

        # Hash Password
        data.password = PasswordHash.hash(data.password)

        user = self.auth_queries.create_user(data)
        return self.ok(message="User Created Successfully", data=user)

    # Login User
    def login_user(self, data):
        """
        This is the function for logging in a user.

        Args:
            data (payload): User login data

        Returns:
            Formatted Response: Login response with JWT token
        """
        user_exist = self.auth_queries.get_user_by_username(data.username)
        if not user_exist:
            return self.unauthorized(message="User Not Found")

        # Verify Password
        if not PasswordHash.verify(data.password, user_exist.password):
            return self.unauthorized(message="Invalid Password")

        token = JWTManager.create_jwt_token({"sub": str(user_exist.id)})

        return self.ok(
            data={
                "access_token": token,
                "token_type": "bearer",
                "id": user_exist.id
            },
            message="Login successful"
        )
