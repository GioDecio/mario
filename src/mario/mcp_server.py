from mcp.server.mcpserver import MCPServer

from mario.transcript import CACHE_DIR, format_compact, get_transcript

TRANSCRIPT_DIR = CACHE_DIR

mcp = MCPServer("mario")


@mcp.tool()
def read_transcript(video_id: str) -> str:
    """Read the full transcript of a YouTube interview.

    Use it to answer questions about what was said in a video. Returns one line
    per caption snippet: `[index] start_seconds text`. Snippets are captions,
    not speaker turns: the speaker is not marked, except sometimes by `>>`.
    """
    return format_compact(get_transcript(video_id, cache_dir=TRANSCRIPT_DIR))


if __name__ == "__main__":
    mcp.run()
