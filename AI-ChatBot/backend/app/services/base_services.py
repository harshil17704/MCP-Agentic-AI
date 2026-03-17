from fastapi import status
from backend.app.core.utils.response_formatter import api_response
from typing import Any, Optional, Dict
from backend.app.core.exceptions import AppException

# Class for Base Services - Commonly used service methods

class BaseService:
    """
    This is the base service class that provides common methods for handling responses and exceptions.

    Functions:
        not_found: Raises a not found exception.
        bad_request: Raises a bad request exception.
        unauthorized: Raises an unauthorized exception.
        internal_server_error: Raises an internal server error exception.
        forbidden: Raises a forbidden exception.
        ok: Returns a success response.
        created: Returns a created response.
        no_content: Returns a no content response.

    Raises:
        AppException: custom exceptions for various HTTP error statuses

    """
    # Method for raising a not found exception
    def not_found(self, message : Optional[str] = None, data : Optional[Any] = None) -> Dict[str, Any]:
        raise AppException(status.HTTP_404_NOT_FOUND, message, data)

    # Method for raising a bad request exception
    def bad_request(self, message : Optional[str] = None, data : Optional[Any] = None) -> Dict[str, Any]:
        raise AppException(status.HTTP_400_BAD_REQUEST, message, data)

    # Method for raising an unauthorized exception
    def unauthorized(self, message : Optional[str] = None, data : Optional[Any] = None) -> Dict[str, Any]:
        raise AppException(status.HTTP_401_UNAUTHORIZED, message, data)

    # Method for raising an internal server error exception
    def internal_server_error(self, message : Optional[str] = None, data : Optional[Any] = None) -> Dict[str, Any]:
        raise AppException(status.HTTP_500_INTERNAL_SERVER_ERROR, message, data)

    # Method for raising a forbidden exception
    def forbidden(self, message : Optional[str] = None, data : Optional[Any] = None) -> Dict[str, Any]:
        raise AppException(status.HTTP_403_FORBIDDEN, message, data)

    # Method for conflict exception
    def conflict(self, message : Optional[str] = None, data : Optional[Any] = None) -> Dict[str, Any]:
        raise AppException(status.HTTP_409_CONFLICT, message, data)

    # Method for unprocessable entity
    def unprocessable(self, message : Optional[str] = None, data : Optional[Any] = None) -> Dict[str, Any]:
        raise AppException(status.HTTP_422_UNPROCESSABLE_CONTENT, message, data)


    # Method for returning a success response
    def ok(self, message : Optional[str] = None, data : Optional[Any] = None) -> Dict[str, Any]:
        return api_response(status.HTTP_200_OK, message, data)

    # Method for returning a created response
    def created(self, message : Optional[str] = None, data : Optional[Any] = None) -> Dict[str, Any]:
        return api_response(status.HTTP_201_CREATED, message, data)

    # Method for returning a no content response
    def no_content(self, message : Optional[str] = None, data : Optional[Any] = None) -> Dict[str, Any]:
        return api_response(status.HTTP_204_NO_CONTENT, message, data)
