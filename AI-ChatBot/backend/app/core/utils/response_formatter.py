from typing import Any, Optional, Dict


def api_response(status: int, message: Optional[str] = None, data: Optional[Any] = None) -> Dict[str, Any]:
    """
    Formats a standardized API response.

    Args:
        status (int): The HTTP status code of the response.
        message (Optional[str]): A message providing additional information about the response.
        data (Optional[Any]): The main data payload of the response.

    Returns:
        Dict[str, Any]: A dictionary representing the formatted API response.
    """
    return {
        "status" : status,
        "message" : message,
        "data" : data
    }
