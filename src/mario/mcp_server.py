from collections.abc import Callable
from functools import wraps

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from mario.config import get_settings
from mario.errors import to_failure
from mario.models import VideoInfo
from mario.pipeline import ingest_video as pl_ingest_video
from mario.pipeline import load_gold, load_silver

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
    """Return the full text of an ingested YouTube video's transcript.

    Use it when you need what is said in the video. Input: video_id, the
    11-character YouTube id. The text starts with title, channel and caption language, then one line per segment: `[index] start-seconds text`.
    Long transcripts can be large. Never downloads: if the video is not ingested yet, call ingest_video first. If you only need title, channel, language or size, use get_video_info instead.
    """

    settings = get_settings()
    return load_gold(video_id, settings)


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False, open_world_hint=True))
@structured_errors
def ingest_video(video_id: str) -> str:
    """Download a YouTube video's captions and save them, so the video can be read.

    Use it when a video is not ingested yet, before read_transcript or
    get_video_info. Input: video_id, the 11-character YouTube id, not the
    URL. It returns a one-line confirmation with id, title and channel, never
    the text: use read_transcript for that. It is the only tool that
    downloads and writes. A video already saved is not downloaded again, so
    calling it twice is safe. It fails if the video has no captions, is
    unavailable or has embedding disabled: do not retry, tell the user. On a
    network or YouTube server error, wait and retry.
    """
    settings = get_settings()
    transcript = pl_ingest_video(video_id, settings)
    return f"Saved {transcript.video_id}: {transcript.title} ({transcript.channel})"


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
@structured_errors
def get_video_info(video_id: str) -> VideoInfo:
    """Return the metadata of an ingested YouTube video, without its text.

    Use it to check that a video is saved, or to learn its title, channel,
    caption language, whether the captions are auto-generated and how many
    segments the transcript has, before deciding to read it. Input: video_id, the 11-character YouTube id. It never returns what is said: for that, use read_transcript.
    Never downloads: if the video is not ingested yet, call ingest_video first.
    """
    settings = get_settings()
    silver_video = load_silver(video_id, settings)

    return VideoInfo(
        video_id=silver_video.video_id,
        title=silver_video.title,
        channel=silver_video.channel,
        language_code=silver_video.language_code,
        is_generated=silver_video.is_generated,
        segment_count=len(silver_video.segments),
    )


if __name__ == "__main__":
    mcp.run()
