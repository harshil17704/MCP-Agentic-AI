# Exception class for application-specific errors
class AppException(Exception):
    """
    Custom exception class for application-specific errors.

    This exception is intended to be raised when the application encounters
    a controlled or expected error scenario. It allows attaching an HTTP
    status code, a human-readable error message, and optional additional data.

    Attributes:
        status_code (int):
            The HTTP status code associated with the error.
        message (str):
            A descriptive message explaining the cause of the error.
        data (Any, optional):
            Optional additional data or context relevant to the error.
    """

    def __init__(self, status_code: int, message: str, data=None):
        """
        Initialize the application exception.

        Args:
            status_code (int):
                The HTTP status code for the error.
            message (str):
                A descriptive error message.
            data (Any, optional):
                Additional contextual data to include with the error.
                Defaults to None.
        """
        self.status_code = status_code
        self.message = message
        self.data = data
