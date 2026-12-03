"""Silver layer: bronze replies cleaned and validated into a Transcript."""

from mario.models import OEmbedResponse, RawCaptions, Transcript, TranscriptSegment


def build_silver(video_id: str, captions: bytes, oembed: bytes) -> Transcript:
    """Merge the video's bronze captions and oEmbed reply into a Transcript."""
    raw_captions = RawCaptions.model_validate_json(captions)
    raw_oembed = OEmbedResponse.model_validate_json(oembed)
    return Transcript(
        video_id=video_id,
        title=raw_oembed.title,
        channel=raw_oembed.author_name,
        language_code=raw_captions.language_code,
        is_generated=raw_captions.is_generated,
        segments=[
            TranscriptSegment(text=text, start=s.start, duration=s.duration)
            for s in raw_captions.snippets
            if (text := " ".join(s.text.split()))
        ],
    )
