from typing import Dict, Any
from abc import ABC, abstractmethod
from .response import ResponseModel

class BaseTool(ABC):
    """
    This is the base class for all the tools defined for the MCP Server.
    """

    name: str
    description: str
    input_schema: Dict[str, Any]

    def __init__(self):
        if not self.name or not self.description:
            raise ValueError("Tool must have a name and description.")

    @abstractmethod
    def execute(self, **kwargs) -> ResponseModel:
        pass

    def get_metadata(self):
        """This function returns the metadata of the tool including its name, description, input schema, and output schema."""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema
        }
