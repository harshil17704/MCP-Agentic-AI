from fastapi import Request
from fastapi.responses import JSONResponse
from backend.app.core.exceptions import AppException

# Function to handle exceptions
async def app_exception_handler(request: Request, exc: AppException):
    """
    This is the function for handling application exceptions

    Args:
        request (Request): The incoming HTTP request.
        exc (AppException): The caught application exception.

    Returns:
        JSONResponse: A JSON response containing the error message and data.
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "message": exc.message,
            "data": exc.data
        }
    )
