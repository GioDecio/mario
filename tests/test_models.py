import pytest
from pydantic import ValidationError

from mario.models import OEmbedResponse, Transcript, TranscriptSegment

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


def _transcript_data(**overrides: object) -> dict[str, object]:
    data: dict[str, object] = {
        "video_id": "dQw4w9WgXcQ",
        "title": "An interview",
        "channel": "A channel",
        "language_code": "en",
        "is_generated": False,
        "segments": [{"text": "Hello", "start": 0.0, "duration": 1.0}],
    }
    return data | overrides


def test_transcript_valid() -> None:
    transcript = Transcript(**_transcript_data())

    assert transcript.channel == "A channel"
    assert transcript.segments == [TranscriptSegment(text="Hello", start=0, duration=1)]


@pytest.mark.parametrize(
    ("field", "value", "error_type"),
    [
        ("video_id", "../etc/x", "string_pattern_mismatch"),
        ("title", "", "string_too_short"),
        ("channel", "", "string_too_short"),
        ("language_code", "e", "string_too_short"),
        ("segments", [], "too_short"),
    ],
)
def test_transcript_rejects_invalid_field(
    field: str, value: object, error_type: str
) -> None:
    with pytest.raises(ValidationError) as exc_info:
        Transcript(**_transcript_data(**{field: value}))

    errors = exc_info.value.errors()
    assert len(errors) == 1
    assert errors[0]["loc"] == (field,)
    assert errors[0]["type"] == error_type


def test_transcript_round_trips_through_json() -> None:
    transcript = Transcript(**_transcript_data())

    assert Transcript.model_validate_json(transcript.model_dump_json()) == transcript


# --- OEmbedResponse ---


def test_oembed_keeps_title_and_channel_and_ignores_the_rest() -> None:
    reply = b'{"title": "An interview", "author_name": "A channel", "width": 200}'

    oembed = OEmbedResponse.model_validate_json(reply)

    assert oembed == OEmbedResponse(title="An interview", author_name="A channel")


@pytest.mark.parametrize("missing", ["title", "author_name"])
def test_oembed_requires_title_and_channel(missing: str) -> None:
    data = {"title": "An interview", "author_name": "A channel"}
    del data[missing]

    with pytest.raises(ValidationError) as exc_info:
        OEmbedResponse(**data)

    assert exc_info.value.errors()[0]["loc"] == (missing,)
