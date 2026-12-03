from typing import Annotated

from fastapi import FastAPI, HTTPException, Path
from youtube_transcript_api import CouldNotRetrieveTranscript

from mario.models import TranscriptSegment
from mario.transcript import VIDEO_ID_PATTERN, get_transcript

app = FastAPI()


@app.get("/transcript/{video_id}")
def transcript_endpoint(
    video_id: Annotated[str, Path(pattern=VIDEO_ID_PATTERN.pattern)],
) -> list[TranscriptSegment]:
    try:
        return get_transcript(video_id)
    except CouldNotRetrieveTranscript as exc:
        raise HTTPException(
            status_code=404, detail=f"transcript not available for {video_id}"
        ) from exc
