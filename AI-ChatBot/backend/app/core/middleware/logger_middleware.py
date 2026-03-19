from starlette.types import ASGIApp, Receive, Scope, Send


class LoggingMiddleware:
    """
    Lightweight ASGI logging middleware that preserves streaming responses.
    """

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        """
        This is the middleware function that logs incoming HTTP requests and outgoing responses, while ensuring that streaming responses are not disrupted.

        Args:
            scope (Scope): The ASGI scope containing request information.
            receive (Receive): The ASGI receive function to get incoming messages.
            send (Send): The ASGI send function to send outgoing messages.
        """

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        method = scope.get("method", "")
        path = scope.get("path", "")
        print(f"Incoming request: {method} {path}")

        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                print(f"Outgoing response: {message['status']}")
            await send(message)

        await self.app(scope, receive, send_wrapper)
