from typing import Any, Optional
from pydantic import BaseModel

class ResponseModel(BaseModel):
    """
    This class is used to return a standardized response model for the MCP server API returning success or error responses.
    """
    status: int
    tool: str
    data: Optional[Any] = None
    message: Optional[str] = None

    @staticmethod
    def success_response(status: int, tool:str, data: Any = None, message: str = "Success"):
        """This funtion is used to return a standardized success response.

        Args:
            status (int): Statuse code of the response.
            tool (str): Tool name associated with the response.
            data (Any, optional): Data to be returned.
            message (str, optional): Message to be returned.
        """
        return ResponseModel(status=status, tool=tool, data=data, message=message)

    @staticmethod
    def error_message(status: int, tool: str, data: Any = None, message: str = "Error"):
        """This fucntion is used to return a standardized error response.

        Args:
            status (int): Status code of the response.
            tool (str): Tool name associated with the response.
            data (Any, optional): Data to be returned.
            message (str, optional): Message to be returned.
        """
        return ResponseModel(status=status, tool=tool, data=data, message=message)
