from mcp.server.fastmcp import FastMCP
from core.registry import ToolRegistry
from core.response import ResponseModel

# Import Tools
from tools.calculator import CalculatorTool
from tools.weather import WeatherTool
from tools.file_reader import FileReaderTool

mcp = FastMCP("MCP Server")

# Register Tools
ToolRegistry.register_tool(CalculatorTool())
ToolRegistry.register_tool(WeatherTool())
ToolRegistry.register_tool(FileReaderTool())

@mcp.tool()
def list_tools():
    """This function is used to get the list of all the registered tools.

    Returns:
        list: A list of registered tool names.
    """
    return ToolRegistry.list_tools()

@mcp.tool()
def execute_tool(tool_name: str, params: dict):
    """This function is used to execute the specified tool with given parameters.

    Args:
        tool_name (str): Name of the tool to be executed.
        params (dict): Parameters required for the tool execution.

    Returns:
        ResponseModel: The response model from the tool execution.
    """
    tool = ToolRegistry.get_tool(tool_name)
    if not tool:
        return ResponseModel.error_message(status=404, tool=tool_name, message="Tool not found.")
    return tool.execute(**params)

if __name__ == "__main__":
    mcp.run()
