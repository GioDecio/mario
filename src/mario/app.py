from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Path
from youtube_transcript_api import CouldNotRetrieveTranscript

from mario.config import Settings, get_settings
from mario.models import VIDEO_ID_PATTERN, TranscriptSegment
from mario.transcript import get_transcript

app = FastAPI()


@app.get("/transcript/{video_id}")
def transcript_endpoint(
    video_id: Annotated[str, Path(pattern=VIDEO_ID_PATTERN.pattern)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> list[TranscriptSegment]:
    try:
        return get_transcript(video_id, cache_dir=settings.videos_dir)
    except CouldNotRetrieveTranscript as exc:
        raise HTTPException(
            status_code=404, detail=f"transcript not available for {video_id}"
        ) from exc
