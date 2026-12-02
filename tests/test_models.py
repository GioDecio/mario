import pytest
from pydantic import ValidationError

from mario.models import TranscriptSegment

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
