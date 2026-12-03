# 02: One document per video, with title and channel

**Status:** next (do before finishing story 03)
**Exam domains:** tool design and MCP integration; context management

As a user, I get each transcript together with the video title and channel,
so Claude does not have to guess who the host and guests are.

## Design
- One JSON document per video in `data/videos/<video_id>.json`:
  `{video_id, title, channel, language_code, is_generated, fetched_at,
  segments: [{text, start, duration}]}`
- `language_code` and `is_generated` come from the library's `FetchedTranscript`;
  auto-generated captions usually lack punctuation and `>>` markers, which makes
  speaker attribution harder
- Same layout would work on S3 (`transcripts/<video_id>.json`): moving there
  is a change of location, not of format
- Title and channel come from YouTube oEmbed (public, no API key)
- The old files in `data/transcripts/` stay untouched as raw data

## Acceptance criteria
- A `Transcript` model holds metadata and segments
- `get_transcript` reads and writes `Transcript` documents in `data/videos/`
- `GET /transcript/{video_id}` returns the whole `Transcript`
- `read_transcript` (MCP) puts title and channel above the compact lines
- The 6 raw files are converted once into `data/videos/`, adding title and channel
- No test calls YouTube or oEmbed

## Tasks
- [ ] `Transcript` model in `src/mario/models.py` (incl. `language_code`, `is_generated`)
- [ ] Fetch title and channel from oEmbed (check which HTTP client is already installed)
- [ ] `Settings` (pydantic-settings) in `src/mario/config.py` with `videos_dir`,
      shared by the API and the MCP server; tests override it. Replaces the
      `TRANSCRIPT_DIR = CACHE_DIR` test seam in `mcp_server.py`
- [ ] `get_transcript` uses `data/videos/` and `Transcript`
- [ ] Endpoint returns `Transcript`; update tests
- [ ] `read_transcript` shows title and channel; update tests
- [ ] One-off conversion script for the raw files

### From code review (2026-12-03)
- [ ] Atomic cache write: temp file in the same folder, then `os.replace`
- [ ] Map errors by kind: no transcript / video unavailable → 404;
      `RequestBlocked` / `IpBlocked` → 503 (retry later)
