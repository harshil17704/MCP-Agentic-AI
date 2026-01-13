from backend.app.core.config import settings
from backend.app.database.connectors.sqlite import SQLiteConnector
from backend.app.database.connectors.postgre import PostgreSQLConnector

# Function for selecting the database engine
def get_engine():
    """
    This is the function for selecting the database engine based on the configuration settings.

    Returns:
        Engine: SQLAlchemy Engine instance connected to the specified database.
    """
    db_type = settings.DB_TYPE.lower()
    db_url = settings.DATABASE_URL

    # Select and create the appropriate database engine
    if db_type == "sqlite":
        return SQLiteConnector(db_url).create_engine()
    elif db_type in ("postgres", "postgresql"):
        return PostgreSQLConnector(db_url).create_engine()
    else:
        raise ValueError("Invalid database type")
