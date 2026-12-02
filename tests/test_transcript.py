import json
from pathlib import Path

import pytest
from youtube_transcript_api import FetchedTranscriptSnippet

from mario import transcript
from mario.models import TranscriptSegment
from mario.transcript import get_transcript

VIDEO_ID = "dQw4w9WgXcQ"

SEGMENTS = [
    TranscriptSegment(text="Welcome to the show", start=0.0, duration=2.5),
    TranscriptSegment(text="Thanks for having me", start=2.5, duration=1.8),
]


@pytest.fixture
def fake_fetch(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Replace the YouTube download and record which ids were requested."""
    calls: list[str] = []

    def fetch(video_id: str) -> list[TranscriptSegment]:
        calls.append(video_id)
        return SEGMENTS

    monkeypatch.setattr(transcript, "_fetch_from_youtube", fetch)
    return calls


def test_cache_miss_fetches_and_saves(tmp_path: Path, fake_fetch: list[str]) -> None:
    result = get_transcript(VIDEO_ID, cache_dir=tmp_path)

    assert result == SEGMENTS
    assert fake_fetch == [VIDEO_ID]
    saved = json.loads((tmp_path / f"{VIDEO_ID}.json").read_text())
    assert saved == [s.model_dump() for s in SEGMENTS]


def test_cache_hit_does_not_fetch(tmp_path: Path, fake_fetch: list[str]) -> None:
    cached = [{"text": "From disk", "start": 1.0, "duration": 2.0}]
    (tmp_path / f"{VIDEO_ID}.json").write_text(json.dumps(cached))

    result = get_transcript(VIDEO_ID, cache_dir=tmp_path)

    assert result == [TranscriptSegment(text="From disk", start=1.0, duration=2.0)]
    assert fake_fetch == []


def test_second_call_uses_cache(tmp_path: Path, fake_fetch: list[str]) -> None:
    get_transcript(VIDEO_ID, cache_dir=tmp_path)
    get_transcript(VIDEO_ID, cache_dir=tmp_path)

    assert fake_fetch == [VIDEO_ID]


def test_creates_missing_cache_dir(tmp_path: Path, fake_fetch: list[str]) -> None:
    cache_dir = tmp_path / "nested" / "transcripts"

    get_transcript(VIDEO_ID, cache_dir=cache_dir)

    assert (cache_dir / f"{VIDEO_ID}.json").exists()


@pytest.mark.parametrize(
    "bad_id", ["", "short", "dQw4w9WgXcQx", "../../etc/x", "dQw4w9WgX/Q"]
)
def test_rejects_invalid_video_id(
    tmp_path: Path, fake_fetch: list[str], bad_id: str
) -> None:
    with pytest.raises(ValueError, match="invalid YouTube video id"):
        get_transcript(bad_id, cache_dir=tmp_path)

    assert fake_fetch == []
    assert list(tmp_path.iterdir()) == []


def test_fetch_from_youtube_converts_snippets(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FakeApi:
        def fetch(self, video_id: str) -> list[FetchedTranscriptSnippet]:
            return [FetchedTranscriptSnippet(text="Hi", start=0.5, duration=1.5)]

    monkeypatch.setattr(transcript, "YouTubeTranscriptApi", FakeApi)

    result = transcript._fetch_from_youtube(VIDEO_ID)

    assert result == [TranscriptSegment(text="Hi", start=0.5, duration=1.5)]
