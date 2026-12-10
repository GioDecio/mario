import sys

from anthropic.types import ToolParam
from mcp import Client
from mcp.client.stdio import StdioServerParameters
from mcp.types import Tool


def server_parameters() -> StdioServerParameters:
    """Return how to launch our MCP server as a subprocess, with the same Python."""
    return StdioServerParameters(
        command=sys.executable, args=["-m", "mario.mcp_server"]
    )


async def list_server_tools() -> list[Tool]:
    """Connect to our MCP server and return the tools it offers."""
    async with Client(server_parameters()) as client:
        result = await client.list_tools()
        return result.tools


def to_anthropic_tool(tool: Tool) -> ToolParam:
    """Convert an MCP tool to the Anthropic tool format.

    Raises ValueError if the tool has no description: Claude picks tools from their descriptions, so a missing one is a server bug to fix, not to hide.
    """
    if not tool.description:
        raise ValueError(f"MCP tool '{tool.name}' has no description")
    return {
        "name": tool.name,
        "description": tool.description,
        "input_schema": tool.input_schema,
    }
