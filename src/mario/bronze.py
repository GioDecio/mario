"""Bronze layer: source replies exactly as received, never validated."""

from urllib.parse import urlencode
from urllib.request import urlopen

from youtube_transcript_api import YouTubeTranscriptApi

from mario.models import TranscriptSegment

OEMBED_URL = "https://www.youtube.com/oembed"


def _fetch_from_youtube(video_id: str) -> list[TranscriptSegment]:
    transcript = YouTubeTranscriptApi().fetch(video_id)
    return [
        TranscriptSegment(text=s.text, start=s.start, duration=s.duration)
        for s in transcript
    ]


def _fetch_oembed(video_id: str) -> bytes:
    """Return YouTube's oEmbed reply for the video: title and channel, as raw JSON."""
    query = urlencode(
        {"url": f"https://www.youtube.com/watch?v={video_id}", "format": "json"}
    )
    with urlopen(f"{OEMBED_URL}?{query}", timeout=10) as response:
        return response.read()
