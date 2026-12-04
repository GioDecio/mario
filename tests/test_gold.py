from mario.gold import format_compact
from mario.models import Transcript, TranscriptSegment


def test_format_compact_has_header_then_one_line_per_segment() -> None:
    transcript = Transcript(
        video_id="dQw4w9WgXcQ",
        title="An interview",
        channel="A channel",
        language_code="en",
        is_generated=True,
        segments=[
            TranscriptSegment(text="Welcome to the show", start=0.0, duration=2.5),
            TranscriptSegment(text=">> Thanks for having me", start=2.48, duration=1.8),
        ],
    )

    assert format_compact(transcript) == (
        "Title: An interview\n"
        "Channel: A channel\n"
        "Captions: auto-generated, language en\n"
        "\n"
        "[0] 0.0 Welcome to the show\n"
        "[1] 2.5 >> Thanks for having me"
    )
