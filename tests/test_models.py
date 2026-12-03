import pytest
from pydantic import ValidationError

from mario.models import Transcript, TranscriptSegment

# --- TranscriptSegment ---


def test_segment_valid() -> None:
    segment = TranscriptSegment(text="Hello", start=1.5, duration=2.0)

    assert segment.text == "Hello"
    assert segment.start == 1.5
    assert segment.duration == 2.0


def test_segment_end_is_start_plus_duration() -> None:
    segment = TranscriptSegment(text="Hello", start=1.5, duration=2.0)

    assert segment.end == pytest.approx(3.5)


def test_segment_zero_start_and_duration_allowed() -> None:
    segment = TranscriptSegment(text="Hi", start=0, duration=0)

    assert segment.end == 0


@pytest.mark.parametrize("field", ["start", "duration"])
def test_segment_rejects_negative_times(field: str) -> None:
    data = {"text": "Hello", "start": 1.0, "duration": 1.0, field: -0.1}

    with pytest.raises(ValidationError) as exc_info:
        TranscriptSegment(**data)

    errors = exc_info.value.errors()
    assert len(errors) == 1
    assert errors[0]["loc"] == (field,)
    assert errors[0]["type"] == "greater_than_equal"


def test_segment_rejects_empty_text() -> None:
    with pytest.raises(ValidationError) as exc_info:
        TranscriptSegment(text="", start=0, duration=1)

    errors = exc_info.value.errors()
    assert errors[0]["loc"] == ("text",)
    assert errors[0]["type"] == "string_too_short"


def test_segment_is_immutable() -> None:
    segment = TranscriptSegment(text="Hello", start=0, duration=1)

    with pytest.raises(ValidationError):
        segment.start = 5


# --- Transcript ---


def transcript_data(**overrides: object) -> dict:
    data = {
        "video_id": "xdmdGTrJ2nI",
        "title": "An interview",
        "channel": "A channel",
        "language_code": "en",
        "is_generated": False,
        "fetched_at": "2026-12-03T10:00:00Z",
        "segments": [{"text": "Hello", "start": 0.0, "duration": 1.5}],
    }
    return data | overrides


def test_transcript_valid() -> None:
    transcript = Transcript.model_validate(transcript_data())

    assert transcript.video_id == "xdmdGTrJ2nI"
    assert transcript.fetched_at.tzinfo is not None
    assert transcript.segments == [
        TranscriptSegment(text="Hello", start=0.0, duration=1.5)
    ]


def test_transcript_round_trips_through_json() -> None:
    transcript = Transcript.model_validate(transcript_data())

    assert Transcript.model_validate_json(transcript.model_dump_json()) == transcript


@pytest.mark.parametrize("bad_id", ["", "short", "dQw4w9WgXcQx", "../../etc/x"])
def test_transcript_rejects_malformed_video_id(bad_id: str) -> None:
    with pytest.raises(ValidationError) as exc_info:
        Transcript.model_validate(transcript_data(video_id=bad_id))

    errors = exc_info.value.errors()
    assert errors[0]["loc"] == ("video_id",)
    assert errors[0]["type"] == "string_pattern_mismatch"


def test_transcript_rejects_datetime_without_timezone() -> None:
    with pytest.raises(ValidationError) as exc_info:
        Transcript.model_validate(transcript_data(fetched_at="2026-12-03T10:00:00"))

    errors = exc_info.value.errors()
    assert errors[0]["loc"] == ("fetched_at",)
    assert errors[0]["type"] == "timezone_aware"


@pytest.mark.parametrize("field", ["title", "channel"])
def test_transcript_rejects_empty_metadata(field: str) -> None:
    with pytest.raises(ValidationError) as exc_info:
        Transcript.model_validate(transcript_data(**{field: ""}))

    assert exc_info.value.errors()[0]["loc"] == (field,)


def test_transcript_reports_position_of_bad_segment() -> None:
    segments = [
        {"text": "ok", "start": 0.0, "duration": 1.0},
        {"text": "", "start": 1.0, "duration": 1.0},
    ]

    with pytest.raises(ValidationError) as exc_info:
        Transcript.model_validate(transcript_data(segments=segments))

    errors = exc_info.value.errors()
    assert errors[0]["loc"] == ("segments", 1, "text")
    assert errors[0]["type"] == "string_too_short"
