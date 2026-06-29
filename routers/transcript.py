from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Transcript
from schemas import TranscriptResponse
from transcript_fetcher import get_fetcher

router = APIRouter(prefix="/transcript", tags=["transcript"])


@router.get("", response_model=TranscriptResponse)
async def get_transcript(
    video_id: str,
    interviewer_name: str,
    title: str | None = None,
    provider: str = "free",
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Transcript).where(Transcript.video_id == video_id))
    existing = result.scalar_one_or_none()
    if existing:
        return existing

    try:
        segments = get_fetcher(provider).fetch(video_id)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    record = Transcript(
        video_id=video_id,
        interviewer_name=interviewer_name,
        title=title or video_id,
        segments=segments,
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)
    return record
