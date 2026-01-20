from fastapi import APIRouter


# Base Router for all endpoints
def create_base_router(prefix : str, tags : list[str]):
    """
    Creates a base router for all endpoints

    Args:
        prefix (str): Prefix for all endpoints
        tags (list[str]): Tags for all endpoints

    Returns:
        APIRouter: Base router
    """
    return APIRouter(prefix = prefix, tags = tags)
