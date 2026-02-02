from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from typing import Optional, Dict, Any

# Class for connecting to a PostgreSQL Database

class PostgreSQLConnector:
    """
    This is the class for connecting to a PostgreSQL Database.

    Provides a method to create a SQLAlchemy engine for PostgreSQL.
    """

    def __init__(self, url : str, connect_args : Optional[Dict[str, Any]] = None):
        """
        Initialize the PostgreSQLConnector.

        Args:
            url (str): Database connection URL.
            connect_args (Optional[Dict[str, Any]], optional): Additional connection arguments. Defaults to None.
        """
        self.url = url
        self.connect_args = connect_args

    def create_engine(self) -> Engine:
        """
        This is the function for creating a PostgreSQL database engine.
        """
        return create_engine(self.url, pool_pre_ping=True)
