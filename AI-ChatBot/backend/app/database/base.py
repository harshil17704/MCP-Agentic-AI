from sqlmodel import SQLModel
from backend.app.database.engine_selector import get_engine

# Get the database engine
engine = get_engine()

# Initialize the database
def init_db():
    """
    This is the function for initializing the database.
    It creates all the tables defined in the SQLModel metadata.
    """
    SQLModel.metadata.create_all(engine)
