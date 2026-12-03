from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from youtube_transcript_api import TranscriptsDisabled

from mario import app as app_module
from mario.app import app
from mario.config import Settings, get_settings
from mario.models import TranscriptSegment

VIDEO_ID = "dQw4w9WgXcQ"
VIDEOS_DIR = Path("/tmp/videos-for-tests")

client = TestClient(app)


@pytest.fixture(autouse=True)
def test_settings() -> Iterator[None]:
    app.dependency_overrides[get_settings] = lambda: Settings(videos_dir=VIDEOS_DIR)
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def fake_get_transcript(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, Path]]:
    """Replace get_transcript with a fake and record each call's arguments."""
    calls: list[tuple[str, Path]] = []

    def fake(video_id: str, cache_dir: Path) -> list[TranscriptSegment]:
        calls.append((video_id, cache_dir))
        return [TranscriptSegment(text="Hello", start=0.0, duration=1.5)]

    monkeypatch.setattr(app_module, "get_transcript", fake)
    return calls


def test_returns_transcript(fake_get_transcript: list[tuple[str, Path]]) -> None:
    response = client.get(f"/transcript/{VIDEO_ID}")

    assert response.status_code == 200
    assert response.json() == [{"text": "Hello", "start": 0.0, "duration": 1.5}]
    assert fake_get_transcript == [(VIDEO_ID, VIDEOS_DIR)]


@pytest.mark.parametrize("bad_id", ["short", "dQw4w9WgXcQx", "dQw4w9WgX.Q"])
def test_invalid_id_returns_422(
    fake_get_transcript: list[tuple[str, Path]], bad_id: str
) -> None:
    response = client.get(f"/transcript/{bad_id}")

    assert response.status_code == 422
    assert fake_get_transcript == []


def test_unavailable_transcript_returns_404(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake(video_id: str, cache_dir: Path) -> list[TranscriptSegment]:
        raise TranscriptsDisabled(video_id)

    monkeypatch.setattr(app_module, "get_transcript", fake)

    response = client.get(f"/transcript/{VIDEO_ID}")

    assert response.status_code == 404
    assert response.json() == {"detail": f"transcript not available for {VIDEO_ID}"}
