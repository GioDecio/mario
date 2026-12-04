"""Gold layer: the transcript as text for Claude."""

from mario.models import Transcript


def format_compact(transcript: Transcript) -> str:
    """Render a header with title and channel, then one line per segment: `[index] start text`."""
    kind = "auto-generated" if transcript.is_generated else "manual"
    header = (
        f"Title: {transcript.title}\n"
        f"Channel: {transcript.channel}\n"
        f"Captions: {kind}, language {transcript.language_code}\n"
    )
    lines = "\n".join(
        f"[{i}] {s.start:.1f} {s.text}" for i, s in enumerate(transcript.segments)
    )
    return f"{header}\n{lines}"
