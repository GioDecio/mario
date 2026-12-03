import re
from pathlib import Path

from pydantic import TypeAdapter
from youtube_transcript_api import YouTubeTranscriptApi

from mario.models import TranscriptSegment

CACHE_DIR = Path("data/transcripts")

# The id becomes a file name, so it must be validated before touching the disk.
VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")

_segments = TypeAdapter(list[TranscriptSegment])


def get_transcript(
    video_id: str, cache_dir: Path = CACHE_DIR
) -> list[TranscriptSegment]:
    """Return the transcript from the cache folder, fetching it from YouTube if missing."""
    if not VIDEO_ID_PATTERN.fullmatch(video_id):
        raise ValueError(f"invalid YouTube video id: {video_id!r}")

    path = cache_dir / f"{video_id}.json"
    if path.exists():
        return _segments.validate_json(path.read_bytes())

    segments = _fetch_from_youtube(video_id)
    cache_dir.mkdir(parents=True, exist_ok=True)
    path.write_bytes(_segments.dump_json(segments))
    return segments


def format_compact(segments: list[TranscriptSegment]) -> str:
    """Render segments for a prompt, one line each: `[index] start text`."""
    return "\n".join(
        f"[{i}] {s.start:.1f} {' '.join(s.text.split())}"
        for i, s in enumerate(segments)
    )


def _fetch_from_youtube(video_id: str) -> list[TranscriptSegment]:
    transcript = YouTubeTranscriptApi().fetch(video_id)
    return [
        TranscriptSegment(text=s.text, start=s.start, duration=s.duration)
        for s in transcript
    ]
