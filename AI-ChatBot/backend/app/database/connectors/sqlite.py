from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from typing import Optional, Dict, Any

# Class for connecting to a SQLite database

class SQLiteConnector:
    """
    This is the class for connecting to a SQLite Database.

    Provides a method to create a SQLAlchemy engine for SQLite.
    """
    def __init__(self , url : str, connect_args : Optional[Dict[str, Any]] = None):
        """
        Initialize the SQLiteConnector.

        Args:
            url (str): Database connection URL.
            connect_args (Optional[Dict[str, Any]], optional): Additional connection arguments. Defaults to None.
        """
        self.url = url
        self.connect_args = connect_args

    def create_engine(self) -> Engine:
        """
        This is the function for creating a SQLite database engine.
        """
        return create_engine(self.url, connect_args={"check_same_thread": False})
