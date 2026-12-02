from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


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
