from mcp.server.fastmcp import FastMCP
from core.registry import ToolRegistry

mcp = FastMCP("MCP Server")

@mcp.tool()
def list_tools():
    """This function is used to get the list of all the registered tools.
    """
    return ToolRegistry.list_tools()

if __name__ == "__main__":
    mcp.run()
