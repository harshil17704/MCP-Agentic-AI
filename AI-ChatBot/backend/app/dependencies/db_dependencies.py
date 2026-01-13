from sqlmodel import Session
from app.database.engine_selector import get_engine
from app.database import base as db_base

# Session Dependency
def get_session():
    """
    This is the dependency function for getting a database session.

    Yields:
        Session: A database session.
    """
    engine = get_engine()
    with Session(engine) as session:
        yield session
