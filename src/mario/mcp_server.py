from mcp.server.mcpserver import MCPServer

from mario.config import get_settings
from mario.transcript import format_compact, get_transcript

mcp = MCPServer("mario")


@mcp.tool()
def read_transcript(video_id: str) -> str:
    """Read the full transcript of a YouTube interview.

    Use it to answer questions about what was said in a video. Returns one line
    per caption snippet: `[index] start_seconds text`. Snippets are captions,
    not speaker turns: the speaker is not marked, except sometimes by `>>`.
    """
    return format_compact(get_transcript(video_id, cache_dir=get_settings().videos_dir))


if __name__ == "__main__":
    mcp.run()
