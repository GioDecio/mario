import re
from typing import Annotated

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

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
    """A YouTube video's transcript with its metadata."""

    model_config = ConfigDict(frozen=True)

    video_id: Annotated[str, Field(pattern=VIDEO_ID_PATTERN.pattern)]
    title: Annotated[str, Field(min_length=1)]
    channel: Annotated[str, Field(min_length=1)]
    language_code: Annotated[str, Field(min_length=2)]
    is_generated: bool
    fetched_at: AwareDatetime
    segments: list[TranscriptSegment]


class OEmbedResponse(BaseModel):
    """YouTube oEmbed reply;"""

    model_config = ConfigDict(frozen=True)

    title: Annotated[str, Field(min_length=1)]
    author_name: Annotated[str, Field(min_length=1)]
