import sys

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
