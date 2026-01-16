from backend.app.repository.base_query import BaseQuery
from backend.app.models.user import User
from sqlmodel import select

class AuthQueries(BaseQuery):
    """
    Query class for handling authentication-related database operations.

    Args:
        BaseQuery: Base query class for common database operations.
    """
    def __init__(self, session):
        super().__init__(session)

    # Register User
    def create_user(self, data):
        """
        This is the function for creating a user.

        Args:
            data: Data for creating a user

        Returns:
            User: Created user object
        """
        user = User(**data.dict())
        return self.save(user)

    # Get User for Login
    def get_user_by_username(self, username):
        """
        This is the function for fetching a user by their username.

        Args:
            username (str): Username of the user

        Returns:
            User: User object if found, otherwise None
        """
        statement = select(User).where(User.username == username)
        return self.session.exec(statement).first()
