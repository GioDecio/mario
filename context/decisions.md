# Decisions

Decisions and their reasons, newest first.

## 2026-12-04: transcript pipeline (story 02)

- Layers on disk: bronze (source replies), silver (validated `Transcript`),
  gold (text for Claude). One folder per layer, mapping 1:1 to S3 prefixes.
  Replaces the single document in `data/videos/` decided on 2026-12-02.
- All validation happens in silver; gold only formats silver.
- Title and channel come from oEmbed, so Claude does not guess the speakers.
- HTTP error mapping, a GET endpoint and migrating old files were cut: not
  exam topics.
- `.env` may hold other tools' keys: `Settings` ignores them and hides input
  values in validation errors.
- pytest sets `pythonpath = ["src"]`: macOS keeps hiding `.venv`, and Python
  3.14 skips hidden `.pth` files.

## 2026-12-04: ingestion entry point

- `POST /transcript/{video_id}` ingests, because it writes. No GET until a
  client that cannot read the files needs one.
- `ingest_video` returns the silver `Transcript`, so callers do not depend on a
  hidden "build, then load" order.
- A rewritten layer forces the later ones to be rewritten (flags, not file
  dates, which would be fragile on object storage). Known limit: a crash between
  silver and gold leaves the old gold.
- The `Makefile` only calls the API; it holds no logic.

## 2026-12-02: MCP server and storage

- `mcp` 2.x: the server class is `MCPServer` (`mcp.server.mcpserver`), not FastMCP.
- MCP tool is `read_transcript`; the core function stays `get_transcript`; the
  FastAPI endpoint function is `transcript_endpoint`. One name per role.
- The MCP server is for questions about content; speaking-time analysis stays in
  Python (story 04). Retrieval is agentic (Claude calls tools), not a fixed RAG
  pipeline with embeddings.
- A manual test showed Claude marks unattributable passages when asked: the
  analysis schema needs `unknown`, `evidence` and `confidence` (story 04).
- Storage: one JSON document per video (metadata + segments), in `data/videos/`.
  Considered SQLite (normalized segments table, or JSON column): rejected as
  more than needed, since access is always by video id and whole document, with
  no relations. The layout maps 1:1 to S3 objects; two files per video were
  rejected because they can drift apart.
- Raw files in `data/transcripts/` are kept as they are; converted documents go
  to `data/videos/`.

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
- The endpoint validates the id with `Path(pattern=...)`, reusing the regex from
  `transcript.py`, so FastAPI returns 422 before any work is done.
- Only `CouldNotRetrieveTranscript` is mapped (to 404). `ValueError` is not
  caught: Pydantic's `ValidationError` subclasses it, and a corrupt cache file
  must surface as a 500, not as a client error.
- The endpoint is a plain `def`: the download blocks, and FastAPI runs sync
  endpoints in a thread pool.
- The API returns segments as JSON objects (standard for clients). When the
  transcript goes to Claude it will be formatted compactly, one numbered line
  per segment, to save tokens.
