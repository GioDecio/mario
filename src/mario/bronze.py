"""Bronze layer: source replies exactly as received, never validated."""

import json
from dataclasses import asdict
from urllib.parse import urlencode
from urllib.request import urlopen

from youtube_transcript_api import YouTubeTranscriptApi

OEMBED_URL = "https://www.youtube.com/oembed"


def fetch_captions(video_id: str) -> bytes:
    """Return the library's transcript (snippets, language, is_generated) as JSON."""
    transcript = YouTubeTranscriptApi().fetch(video_id)
    return json.dumps(asdict(transcript), ensure_ascii=False).encode()


def fetch_oembed(video_id: str) -> bytes:
    """Return YouTube's oEmbed reply for the video: title and channel, as raw JSON."""
    query = urlencode(
        {"url": f"https://www.youtube.com/watch?v={video_id}", "format": "json"}
    )
    with urlopen(f"{OEMBED_URL}?{query}", timeout=10) as response:
        return response.read()
