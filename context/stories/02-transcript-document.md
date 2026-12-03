# 02: Transcript pipeline (bronze, silver, gold) with title and channel

**Status:** in progress (do before finishing story 03)
**Exam domains:** tool design and MCP integration; context management

As a user, I get each transcript together with the video title and channel,
so Claude does not have to guess who the host and guests are.

## Design: medallion pipeline, one video at a time
| Layer  | Content                                              | Path                                   |
|--------|------------------------------------------------------|----------------------------------------|
| Bronze | source replies as received: captions, oEmbed JSON    | `data/bronze/captions/<id>.json`, `data/bronze/oembed/<id>.json` |
| Silver | validated `Transcript` document (metadata + segments) | `data/silver/<id>.json`                |
| Gold   | text for Claude: title/channel header + compact lines | `data/gold/<id>.txt`                   |

- `build(video_id)` creates each missing layer from the one before: bronze
  downloads, silver merges and validates, gold formats. Each step only runs if
  its output is missing, so a rebuild of silver/gold never calls YouTube
- A rebuild command regenerates silver and gold from bronze (e.g. after a change
  to validation or to the compact format)
- API reads silver; MCP server reads gold
- Captions bronze keeps the library data: segments, `language_code`,
  `is_generated`. Auto-generated captions can still carry `>>` markers
- Title and channel come from YouTube oEmbed (public, no API key). oEmbed is
  called first (cheap); it can answer 401 when embedding is disabled
- Every write is atomic (temp file + `os.replace`, temp removed on any failure)
- Same layout maps to S3 prefixes (`bronze/`, `silver/`, `gold/`)

## Layer responsibilities
- Bronze: raw replies, no validation except the video id (it becomes the file name)
- Silver: merges captions and oEmbed into a `Transcript` (metadata: video id,
  title, channel, `language_code`, `is_generated`; plus segments); drops empty or
  whitespace-only snippets; collapses whitespace and newlines in the text; keeps
  `>>` markers. All Pydantic validation happens here
- Gold: the output of `format_compact(transcript)`, which reads silver only and
  adds no information: title/channel header, then `[i] start text` lines with
  `start` rounded to one decimal
- oEmbed failure: no `Transcript` is built; the API answers 404

## Acceptance criteria
- `data/bronze`, `data/silver`, `data/gold` are filled by `build(video_id)`
- Deleting silver or gold and rebuilding does not contact YouTube
- `GET /transcript/{video_id}` returns the silver `Transcript`
- `read_transcript` (MCP) returns the gold text: title and channel above the compact lines
- The 6 old files in `data/transcripts/` become captions bronze; their missing
  `language_code` and `is_generated` are fetched once (track list, no caption download)
- No test calls YouTube or oEmbed

## Tasks
- [x] `Transcript` model in `src/mario/models.py` (incl. `language_code`, `is_generated`)
- [ ] `OEmbedResponse` model and `_fetch_oembed` (`urllib`, no new dependency)
- [ ] `Settings` (pydantic-settings) in `src/mario/config.py`, shared by the API
      and the MCP server; tests override it
- [ ] `Settings`: replace `videos_dir` with `data_dir` (bronze/silver/gold below it)
- [ ] Atomic write helper (temp file cleaned up on any failure)
- [ ] Bronze: save captions (segments, `language_code`, `is_generated`) and oEmbed reply
- [ ] Silver: bronze → `Transcript`
- [ ] Gold: `format_compact(transcript)` returns header + compact lines
- [ ] `build(video_id)` and a rebuild command for silver and gold
- [ ] Endpoint returns silver `Transcript`; MCP `read_transcript` returns gold
- [ ] Error mapping: no transcript / video unavailable → 404;
      `RequestBlocked` / `IpBlocked` → 503; oEmbed failure → 404
- [ ] Move the 6 old files into captions bronze, fetch their missing fields once
