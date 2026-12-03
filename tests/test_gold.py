from mario.gold import format_compact
from mario.models import TranscriptSegment


def test_format_compact_one_line_per_segment() -> None:
    segments = [
        TranscriptSegment(text="Welcome to the show", start=0.0, duration=2.5),
        TranscriptSegment(text=">> Thanks for\nhaving me", start=2.48, duration=1.8),
    ]

    result = format_compact(segments)

    assert result == "[0] 0.0 Welcome to the show\n[1] 2.5 >> Thanks for having me"
