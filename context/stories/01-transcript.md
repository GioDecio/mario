# 01: Return the transcript of a YouTube video

**Status:** done

As a user, I give a YouTube video id and get back its transcript as JSON.

## Acceptance criteria
- `GET /transcript/{video_id}` returns a list of `{text, start, duration}`
- A transcript already in `data/transcripts/<video_id>.json` is served without calling YouTube
- A transcript fetched from YouTube is saved in `data/transcripts/`
- An invalid video id is rejected before any download or file access
- No test calls YouTube

## Tasks
- [x] `TranscriptSegment` model (`src/mario/models.py`)
- [x] Fetch with folder cache: `get_transcript` (`src/mario/transcript.py`)
- [x] Ignore `data/` in git
- [x] Endpoint `GET /transcript/{video_id}` (`src/mario/app.py`)
- [x] Map errors to HTTP codes: invalid id → 422, transcript unavailable → 404
- [x] Endpoint tests with FastAPI `TestClient`, `get_transcript` faked
- [x] Manual check with a transcript from `data/transcripts/`
