from collections.abc import Callable
from functools import wraps

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from mario.config import get_settings
from mario.errors import to_failure
from mario.pipeline import ingest_video as pl_ingest_video
from mario.pipeline import load_gold

mcp = MCPServer("mario")


def structured_errors[**P, R](tool: Callable[P, R]) -> Callable[P, R]:
    """Turn any exception raised by `tool` into a ToolError carrying a ToolFailure."""

    @wraps(tool)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            return tool(*args, **kwargs)
        except Exception as error:
            raise ToolError(to_failure(error).model_dump_json()) from error

    return wrapper


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
@structured_errors
def read_transcript(video_id: str) -> str:
    """Return the saved transcript of an ingested YouTube video. Never downloads."""
    settings = get_settings()
    return load_gold(video_id, settings)


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, open_world_hint=True))
@structured_errors
def ingest_video(video_id: str) -> str:
    """Download and save the transcript of a YouTube video."""
    settings = get_settings()
    transcript = pl_ingest_video(video_id, settings)
    return f"Saved {transcript.video_id}: {transcript.title} ({transcript.channel})"


if __name__ == "__main__":
    mcp.run()
