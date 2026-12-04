from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from mario.config import get_settings
from mario.pipeline import load_gold

mcp = MCPServer("mario")


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def read_transcript(video_id: str) -> str:
    """Return the saved transcript of an ingested YouTube video. Never downloads."""
    settings = get_settings()
    return load_gold(video_id, settings)


if __name__ == "__main__":
    mcp.run()
