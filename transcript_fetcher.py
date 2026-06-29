import json
from abc import ABC, abstractmethod
from pathlib import Path

import requests
from youtube_transcript_api import TranscriptsDisabled, YouTubeTranscriptApi

from config import settings

CACHE_DIR = Path("cache")

SERPAPI_TRANSCRIPT_URL = "https://serpapi.com/search"


class TranscriptFetcher(ABC):
    def fetch(self, video_id: str) -> list[dict]:
        cache_file = CACHE_DIR / f"{video_id}.json"
        if cache_file.exists():
            return json.loads(cache_file.read_text())
        segments = self._fetch_remote(video_id)
        CACHE_DIR.mkdir(exist_ok=True)
        cache_file.write_text(json.dumps(segments))
        return segments

    @abstractmethod
    def _fetch_remote(self, video_id: str) -> list[dict]: ...


class YouTubeTranscriptFetcher(TranscriptFetcher):
    def _fetch_remote(self, video_id: str) -> list[dict]:
        try:
            from http.cookiejar import MozillaCookieJar

            session = requests.Session()
            jar = MozillaCookieJar("cookies.txt")
            jar.load(ignore_discard=True, ignore_expires=True)
            session.cookies = jar
            api = YouTubeTranscriptApi(http_client=session)
            transcript = api.fetch(video_id)
            return [
                {"text": s.text, "start": s.start, "duration": s.duration}
                for s in transcript
            ]
        except TranscriptsDisabled:
            raise ValueError(f"Transcript not available for video {video_id}")


class SerpApiTranscriptFetcher(TranscriptFetcher):
    def __init__(self, api_key: str):
        self._api_key = api_key

    def _fetch_remote(self, video_id: str) -> list[dict]:
        response = requests.get(
            SERPAPI_TRANSCRIPT_URL,
            params={
                "engine": "youtube_video_transcript",
                "v": video_id,
                "api_key": self._api_key,
            },
        )
        if response.status_code != 200:
            raise ValueError(f"SerpAPI error {response.status_code}: {response.text}")
        data = response.json()
        raw = data.get("transcript")
        if not raw:
            raise ValueError(
                f"No transcript found in SerpAPI response for video {video_id}"
            )
        segments = []
        for i, s in enumerate(raw):
            start = s["start_ms"] / 1000.0
            if i + 1 < len(raw):
                duration = (raw[i + 1]["start_ms"] - s["start_ms"]) / 1000.0
            else:
                duration = 3.0  # fallback for last segment
            segments.append(
                {"text": s["snippet"], "start": start, "duration": duration}
            )
        return segments


def get_fetcher(provider: str) -> TranscriptFetcher:
    if provider == "serpapi":
        return SerpApiTranscriptFetcher(api_key=settings.serpapi_api_key)
    return YouTubeTranscriptFetcher()


# Backwards-compatible shim
def fetch_transcript(video_id: str) -> list[dict]:
    return get_fetcher("free").fetch(video_id)
