from typing import Dict
from .base_tool import BaseTool

class ToolRegistry:
    """
    This class is used to register and manage tools for the MCP Server.
    """
    _tools: Dict[str, BaseTool] = {}

    @classmethod
    def register_tool(cls, tool: BaseTool):
        """This is function is used to register the tool.

        Args:
            tool (BaseTool): The tool to be registered.
        """
        cls._tools[tool.name] = tool

    @classmethod
    def get_tool(cls, name:str) -> BaseTool:
        """This function is used to get the tool by its name.

        Args:
            name (str): Name of the tool.

        Returns:
            BaseTool: The tool Instance.
        """
        return cls._tools.get(name)

    @classmethod
    def list_tools(cls) -> Dict[str, BaseTool]:
        """This function is used to get the list of all the registered tools.

        Returns:
            Dict[str, BaseTool]: A dictionary of tool names and their instances.
        """
        return list(cls._tools.keys())
