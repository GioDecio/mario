import json
from collections.abc import Iterator
from pathlib import Path

import pytest

from mario.config import get_settings
from mario.mcp_server import read_transcript

VIDEO_ID = "dQw4w9WgXcQ"


@pytest.fixture
def transcript_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    monkeypatch.setenv("MARIO_VIDEOS_DIR", str(tmp_path))
    get_settings.cache_clear()
    yield tmp_path
    get_settings.cache_clear()


def test_read_transcript_returns_compact_lines(transcript_dir: Path) -> None:
    segments = [
        {"text": "Welcome to the show", "start": 0.0, "duration": 2.5},
        {"text": ">> Thanks for\nhaving me", "start": 2.48, "duration": 1.8},
    ]
    (transcript_dir / f"{VIDEO_ID}.json").write_text(json.dumps(segments))

    result = read_transcript(VIDEO_ID)

    assert result == "[0] 0.0 Welcome to the show\n[1] 2.5 >> Thanks for having me"


def test_read_transcript_rejects_invalid_id(transcript_dir: Path) -> None:
    with pytest.raises(ValueError, match="invalid YouTube video id"):
        read_transcript("../../etc/x")
