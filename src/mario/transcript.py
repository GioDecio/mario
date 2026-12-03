from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

from pydantic import TypeAdapter
from youtube_transcript_api import YouTubeTranscriptApi

from mario.models import VIDEO_ID_PATTERN, OEmbedResponse, TranscriptSegment

OEMBED_URL = "https://www.youtube.com/oembed"

_segments = TypeAdapter(list[TranscriptSegment])


def get_transcript(video_id: str, cache_dir: Path) -> list[TranscriptSegment]:
    """Return the transcript from the cache folder, fetching it from YouTube if missing."""
    # The id becomes a file name, so it must be validated before touching the disk.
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


def _fetch_oembed(video_id: str) -> OEmbedResponse:
    query = urlencode(
        {"url": f"https://www.youtube.com/watch?v={video_id}", "format": "json"}
    )
    with urlopen(f"{OEMBED_URL}?{query}", timeout=10) as response:
        return OEmbedResponse.model_validate_json(response.read())
