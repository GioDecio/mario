"""Gold layer: the transcript as text for Claude."""

from mario.models import TranscriptSegment


def format_compact(segments: list[TranscriptSegment]) -> str:
    """Render segments for a prompt, one line each: `[index] start text`."""
    return "\n".join(
        f"[{i}] {s.start:.1f} {' '.join(s.text.split())}"
        for i, s in enumerate(segments)
    )
