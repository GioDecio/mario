import re
from typing import Annotated

import anthropic
from pydantic import BaseModel, ConfigDict, Field

# The id becomes a file name, so it must be validated before touching the disk.
VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")


class MalformedVideoId(ValueError):
    """The text given is not shaped like a YouTube video id."""


def validate_video_id(video_id: str) -> None:
    """Raise MalformedVideoId unless `video_id` looks like a YouTube video id."""
    if not VIDEO_ID_PATTERN.fullmatch(video_id):
        raise MalformedVideoId(f"invalid YouTube video id: {video_id!r}")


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


class VideoInfo(BaseModel):
    """A saved video's metadata and the size of its transcript, without the segments."""

    model_config = ConfigDict(frozen=True)

    video_id: str
    title: str
    channel: str
    language_code: Annotated[str, Field(description="Caption language, e.g. 'en'.")]
    is_generated: Annotated[
        bool, Field(description="True if the captions are auto-generated.")
    ]
    segment_count: Annotated[
        int, Field(ge=0, description="Number of caption segments in the transcript.")
    ]


class OEmbedResponse(BaseModel):
    """The fields used from YouTube's oEmbed reply; the others are ignored."""

    model_config = ConfigDict(frozen=True)

    title: Annotated[str, Field(min_length=1)]
    author_name: Annotated[str, Field(min_length=1, description="Channel name.")]


class RawSnippet(BaseModel):
    """One caption snippet as saved in bronze: text may be empty or messy."""

    text: str
    start: float
    duration: float


class RawCaptions(BaseModel):
    """The fields used from the captions bronze file; the others are ignored."""

    language_code: str
    is_generated: bool
    snippets: list[RawSnippet]


class AgentSession(BaseModel):
    """State that survives across the messages of one agent session."""

    ingest_count: int = 0
    messages: list[anthropic.types.MessageParam] = []
    awaiting_confirmation: bool = False
