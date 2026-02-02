from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send
from backend.app.core.config import settings
from backend.app.core.security.jwt_manager import JWTManager

class AuthMiddleware:
    """
    Middleware that handles JWT-based uthentication for incoming HTTP requests.

    This middleware:
    - Allows public (unauthenticated) access to paths defined in `settings.PUBLIC_PATH`
      using prefix matching.
    - Validates the `Authorization` header for protected routes.
    - Ensures the token follows the `Bearer <token>` format.
    - Verifies the JWT token using `JWTManager.verify_jwt_token`.
    - Injects the decoded token payload into `scope["user"]` for downstream access.

    If authentication fails, the middleware returns a JSON error response with a 401
    status code and does not proceed to the application.
    """
    def __init__(self, app: ASGIApp):
        """
        Initialize the AuthMiddleware with the given ASGI application.

        Args:
            app (ASGIApp): The ASGI application to wrap with the middleware.
        """
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        """
        Process an incoming ASGI request.

        Args:
            scope (Scope): The ASGI scope for the request.
            receive (Receive): The ASGI receive callable.
            send (Send): The ASGI send callable.

        Returns:
            None

        Authentication Flow:
        --------------------
        1. Non-HTTP scope types (e.g., WebSocket) bypass authentication.
        2. Paths matching any prefix in `settings.PUBLIC_PATH` bypass authentication.
        3. The middleware expects an `Authorization` header in the form:
               Bearer <token>
        4. The JWT token is verified; if invalid or expired, a 401 response is returned.
        5. On success, the decoded payload is attached to `scope["user"]`, and the
           request continues to the next application.
        """

        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        if scope["method"] == "OPTIONS":
            return await self.app(scope, receive, send)

        request = Request(scope, receive=receive)
        path = request.url.path

        # Allow PUBLIC paths (prefix match)
        if any(path.startswith(p) for p in settings.PUBLIC_PATH):
            return await self.app(scope, receive, send)

        # Check token
        auth_header = request.headers.get("authorization")
        if not auth_header:
            response = JSONResponse(
                {"status": 401, "message": "Missing Authorization header", "data": None},
                status_code=401,
            )
            return await response(scope, receive, send)

        # Validate Bearer token format
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            response = JSONResponse(
                {"status": 401, "message": "Invalid Authorization header", "data": None},
                status_code=401,
            )
            return await response(scope, receive, send)

        # Verify JWT token
        token = parts[1]
        payload = JWTManager.verify_jwt_token(token)
        if payload is None:
            response = JSONResponse(
                {"status": 401, "message": "Invalid or expired token", "data": None},
                status_code=401,
            )
            return await response(scope, receive, send)

        scope["user"] = payload
        return await self.app(scope, receive, send)
