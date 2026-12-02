# Decisions

Decisions and their reasons, newest first.

## 2026-12-02: transcript story

- Transcripts come from YouTube via `youtube-transcript-api`, as in v1 on `main`.
  No cookies, SerpAPI or yt-dlp until YouTube actually blocks us.
- Cache is a folder, `data/transcripts/<video_id>.json`, not a database: no new
  dependencies. Local transcripts placed there act as a fake YouTube in dev.
  `data/` is git-ignored (third-party text).
- Cache and download are plain functions composed in `get_transcript`, not an
  abstract base class with inheritance as in v1.
- The video id is validated (11 chars, `[A-Za-z0-9_-]`) before use, because it
  becomes a file name (path traversal).
- `TranscriptSegment` keeps the library's names (`text`, `start`, `duration`),
  checked in the library source. `duration` is time on screen, not speech, and
  snippets can overlap (897 of 915 in `xdmdGTrJ2nI`): the analysis must not sum
  durations.
- Participant and analysis models were drafted and then removed: they belong to
  the speaker-analysis story.
