from backend.app.repository.base_query import BaseQuery
from backend.app.models.user import User
from sqlmodel import select

# Class for User Queries

class UserQueries(BaseQuery):
    """
    Query class for handling user-related database operations.

    Args:
        BaseQuery: Base query class for common database operations.
    """
    def __init__(self, session):
        super().__init__(session)

    # Get User Profile
    def get_me(self, user):
        """
        This is the function for fetching the current user's profile.
        Args:
            user (User): The user object.

        Returns:
            User: The user object if found, otherwise None
        """
        return self.session.get(User, user.id)
