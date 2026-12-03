import io
from urllib.parse import parse_qs, urlsplit

import pytest
from youtube_transcript_api import FetchedTranscriptSnippet

from mario import bronze
from mario.models import TranscriptSegment

VIDEO_ID = "dQw4w9WgXcQ"


def test_fetch_oembed_returns_reply_unchanged(monkeypatch: pytest.MonkeyPatch) -> None:
    reply = b'{"title": "An interview", "author_name": "A channel", "extra": 1}'
    requested: list[str] = []

    def fake_urlopen(url: str, timeout: float) -> io.BytesIO:
        requested.append(url)
        return io.BytesIO(reply)

    monkeypatch.setattr(bronze, "urlopen", fake_urlopen)

    assert bronze._fetch_oembed(VIDEO_ID) == reply
    url = urlsplit(requested[0])
    assert url.netloc == "www.youtube.com"
    assert url.path == "/oembed"
    assert parse_qs(url.query) == {
        "url": [f"https://www.youtube.com/watch?v={VIDEO_ID}"],
        "format": ["json"],
    }


def test_fetch_from_youtube_converts_snippets(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FakeApi:
        def fetch(self, video_id: str) -> list[FetchedTranscriptSnippet]:
            return [FetchedTranscriptSnippet(text="Hi", start=0.5, duration=1.5)]

    monkeypatch.setattr(bronze, "YouTubeTranscriptApi", FakeApi)

    result = bronze._fetch_from_youtube(VIDEO_ID)

    assert result == [TranscriptSegment(text="Hi", start=0.5, duration=1.5)]
