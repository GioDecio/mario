import json
from pathlib import Path

import pytest

from mario import mcp_server
from mario.mcp_server import read_transcript

VIDEO_ID = "dQw4w9WgXcQ"


@pytest.fixture
def transcript_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(mcp_server, "TRANSCRIPT_DIR", tmp_path)
    return tmp_path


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
