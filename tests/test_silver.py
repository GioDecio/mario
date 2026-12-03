import json

import pytest
from pydantic import ValidationError

from mario.models import Transcript, TranscriptSegment
from mario.silver import build_silver

VIDEO_ID = "dQw4w9WgXcQ"
OEMBED = json.dumps({"title": "An interview", "author_name": "A channel"}).encode()


def captions(*snippets: dict[str, object]) -> bytes:
    return json.dumps(
        {
            "snippets": list(snippets),
            "video_id": VIDEO_ID,
            "language": "English",
            "language_code": "en",
            "is_generated": True,
        }
    ).encode()


def test_build_silver_merges_captions_and_oembed() -> None:
    transcript = build_silver(
        VIDEO_ID, captions({"text": "Hello", "start": 0.0, "duration": 1.0}), OEMBED
    )

    assert transcript == Transcript(
        video_id=VIDEO_ID,
        title="An interview",
        channel="A channel",
        language_code="en",
        is_generated=True,
        segments=[TranscriptSegment(text="Hello", start=0.0, duration=1.0)],
    )


def test_build_silver_cleans_text() -> None:
    raw = captions(
        {"text": "  Welcome\nto  the show ", "start": 0.0, "duration": 2.5},
        {"text": "", "start": 2.5, "duration": 0.1},
        {"text": " \n ", "start": 2.6, "duration": 0.1},
        {"text": ">> Thanks", "start": 2.7, "duration": 1.0},
    )

    transcript = build_silver(VIDEO_ID, raw, OEMBED)

    assert [s.text for s in transcript.segments] == ["Welcome to the show", ">> Thanks"]


def test_build_silver_rejects_oembed_without_title() -> None:
    oembed = json.dumps({"author_name": "A channel"}).encode()

    with pytest.raises(ValidationError):
        build_silver(
            VIDEO_ID, captions({"text": "Hi", "start": 0, "duration": 1}), oembed
        )


def test_build_silver_rejects_captions_with_no_text() -> None:
    with pytest.raises(ValidationError):
        build_silver(
            VIDEO_ID, captions({"text": " ", "start": 0, "duration": 1}), OEMBED
        )
