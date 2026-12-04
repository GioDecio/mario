from fastapi import FastAPI

from mario.config import get_settings
from mario.models import Transcript
from mario.pipeline import ingest_video

app = FastAPI()


@app.post("/transcript/{video_id}")
def ingest_transcript(video_id: str) -> Transcript:
    return ingest_video(video_id, get_settings())
