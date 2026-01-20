from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware for logging incoming requests and outgoing responses

    Args:
        BaseHTTPMiddleware: The base HTTP middleware class.
    """

    # Dispatch method to log requests and responses
    async def dispatch(self, request: Request, call_next):
        """
        Dispatch the request and log the incoming request and outgoing response.

        Args:
            request (Request): The incoming HTTP request.
            call_next: The next middleware or application in the chain.

        Returns:
            Response: The HTTP response.
        """
        method = request.method
        path = request.url.path
        print(f"Incoming request: {method} {path}")
        response = await call_next(request)
        print(f"Outgoing response: {response.status_code}")
        return response
