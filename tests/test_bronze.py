import io
import json
from urllib.parse import parse_qs, urlsplit

import pytest
from youtube_transcript_api import FetchedTranscript, FetchedTranscriptSnippet

from mario import bronze

VIDEO_ID = "dQw4w9WgXcQ"
OEMBED = b'{"title": "An interview", "author_name": "A channel", "extra": 1}'


def test_fetch_captions_keeps_library_data(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeApi:
        def fetch(self, video_id: str) -> FetchedTranscript:
            return FetchedTranscript(
                snippets=[FetchedTranscriptSnippet(text="", start=0.5, duration=1.5)],
                video_id=video_id,
                language="English (auto-generated)",
                language_code="en",
                is_generated=True,
            )

    monkeypatch.setattr(bronze, "YouTubeTranscriptApi", FakeApi)

    saved = json.loads(bronze.fetch_captions(VIDEO_ID))

    assert saved == {
        "snippets": [{"text": "", "start": 0.5, "duration": 1.5}],
        "video_id": VIDEO_ID,
        "language": "English (auto-generated)",
        "language_code": "en",
        "is_generated": True,
    }


def test_fetch_oembed_returns_reply_unchanged(monkeypatch: pytest.MonkeyPatch) -> None:
    requested: list[str] = []

    def fake_urlopen(url: str, timeout: float) -> io.BytesIO:
        requested.append(url)
        return io.BytesIO(OEMBED)

    monkeypatch.setattr(bronze, "urlopen", fake_urlopen)

    assert bronze.fetch_oembed(VIDEO_ID) == OEMBED
    url = urlsplit(requested[0])
    assert url.netloc == "www.youtube.com"
    assert url.path == "/oembed"
    assert parse_qs(url.query) == {
        "url": [f"https://www.youtube.com/watch?v={VIDEO_ID}"],
        "format": ["json"],
    }
