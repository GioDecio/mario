from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TranscriptSegment(BaseModel):
    text: str
    start: float
    duration: float


class TranscriptResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    video_id: str
    interviewer_name: str
    title: str
    segments: list[TranscriptSegment]
    created_at: datetime
