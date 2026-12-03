import re
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

# The id becomes a file name, so it must be validated before touching the disk.
VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")


class TranscriptSegment(BaseModel):
    """One caption snippet of a YouTube transcript."""

    model_config = ConfigDict(frozen=True)

    text: Annotated[str, Field(min_length=1)]
    start: Annotated[float, Field(ge=0, description="Seconds from video start.")]
    duration: Annotated[
        float,
        Field(
            ge=0,
            description="Seconds on screen, not speech length; snippets may overlap.",
        ),
    ]

    @property
    def end(self) -> float:
        return self.start + self.duration


class Transcript(BaseModel):
    """A YouTube video's transcript with the metadata that identifies its speakers."""

    model_config = ConfigDict(frozen=True)

    video_id: Annotated[str, Field(pattern=VIDEO_ID_PATTERN.pattern)]
    title: Annotated[str, Field(min_length=1)]
    channel: Annotated[str, Field(min_length=1)]
    language_code: Annotated[str, Field(min_length=2)]
    is_generated: bool
    segments: Annotated[list[TranscriptSegment], Field(min_length=1)]


class OEmbedResponse(BaseModel):
    """The fields used from YouTube's oEmbed reply; the others are ignored."""

    model_config = ConfigDict(frozen=True)

    title: Annotated[str, Field(min_length=1)]
    author_name: Annotated[str, Field(min_length=1, description="Channel name.")]
