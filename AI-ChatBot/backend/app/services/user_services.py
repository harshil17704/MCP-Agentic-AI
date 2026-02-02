from backend.app.services.base_services import BaseService
from backend.app.repository.user_query import UserQueries
from backend.app.models.user import User

# Class for User Logic
class UserService(BaseService):
    """
    Service class for handling user-related operations.

    Args:
        BaseService: Base service class for common functionality.
    """
    def __init__(self, session):
        """
        Initializes the UserService with a database session.

        Args:
            session: Database session object.
        """
        self.session = session
        self.user_queries = UserQueries(session)

    # Get Me
    def get_me(self, current_user):
        """
        This is the function for fetching the current user's profile.

        Args:
            current_user (User): The current user object.

        Returns:
            User: The current user object.
        """
        return self.ok(message="User Found", data=current_user)
