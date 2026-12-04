# 02: Transcript pipeline (bronze, silver, gold) with title and channel

**Status:** done (2026-12-04)
**Exam domains:** tool design and MCP integration; context management

As a user, I get each transcript together with the video title and channel,
so Claude does not have to guess who the host and guests are.

## Design: medallion pipeline, one video at a time
| Layer  | Content                                              | Path                                   |
|--------|------------------------------------------------------|----------------------------------------|
| Bronze | source replies as received: captions, oEmbed JSON    | `data/bronze/captions/<id>.json`, `data/bronze/oembed/<id>.json` |
| Silver | validated `Transcript` document (metadata + segments) | `data/silver/<id>.json`                |
| Gold   | text for Claude: title/channel header + compact lines | `data/gold/<id>.txt`                   |

- `ingest_video(video_id)` creates each layer from the one before: bronze
  downloads, silver merges and validates, gold formats. A step runs if its output
  is missing or the layer before it was just rewritten, so rebuilding silver or
  gold never calls YouTube
- To rebuild, delete the silver (or gold) file and ingest again
- API ingests and returns silver; MCP server reads gold (story 03)
- Captions bronze keeps the library data: segments, `language_code`,
  `is_generated`. Auto-generated captions can still carry `>>` markers
- Title and channel come from YouTube oEmbed (public, no API key). oEmbed is
  called first (cheap); it can answer 401 when embedding is disabled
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
- oEmbed failure: no `Transcript` is built

## Acceptance criteria
- `data/bronze`, `data/silver`, `data/gold` are filled by `ingest_video(video_id)`
- Deleting silver or gold and ingesting again does not contact YouTube
- Rewriting silver also rewrites gold
- `POST /transcript/{video_id}` ingests the video and returns the silver `Transcript`
- `make run` and `make build VIDEO=<id>` do the above from the terminal
- No test calls YouTube or oEmbed

## Tasks
- [x] `Transcript` model in `src/mario/models.py` (incl. `language_code`, `is_generated`)
- [x] `OEmbedResponse` model and `_fetch_oembed` (`urllib`, no new dependency)
- [x] `Settings` (pydantic-settings) in `src/mario/config.py`: `data_dir`, and a
      folder per layer below it, each overridable; tests override it
- [x] Bronze: save captions (segments, `language_code`, `is_generated`) and oEmbed reply
- [x] Silver: bronze → `Transcript`
- [x] Gold: `format_compact(transcript)` returns header + compact lines
- [x] `ingest_video(video_id)`, rewriting later layers when an earlier one changes
- [x] `POST /transcript/{video_id}` returns silver `Transcript`
- [x] `Makefile` with `run` and `build`

## Out of scope (not exam topics)
HTTP error mapping, a GET endpoint, and migrating the old files in
`data/transcripts/` (ingest them again if needed). MCP `read_transcript`
moved to story 03.
