# 03: MCP server with well-described tools and structured errors

**Status:** in progress
**Exam exercise:** 1, multi-tool agent (section 8): tool definitions and structured errors
**Exam domains:** tool design and MCP integration; context management and reliability

As a user, in Claude Code I can ingest an interview and ask questions about
saved ones (summaries, what a guest said, which interviews mention X). When
something fails, Claude knows whether to retry, fix its input or tell me.
No speaking-time arithmetic here.

## Surface
| Name | Kind | Does | Writes |
|---|---|---|---|
| catalogue | resource | saved videos: id, title, channel, language | no |
| `ingest_video` | tool | calls the pipeline for one video | yes |
| `read_transcript` | tool | gold text of one video, paged | no |
| `search_transcripts` | tool | keyword hits across saved videos | no |

`read_transcript` and `search_transcripts` are deliberately close: their
descriptions must make Claude pick the right one.

## Error shape
Every failing tool call is marked as an error and carries:
- `errorCategory`: `transient`, `validation` or `permission`
- `isRetryable`: boolean
- `message`: what happened and what to do next, with no secrets or raw traces

| Case | Category | Retryable |
|---|---|---|
| malformed video id, page out of range | validation | no |
| video not ingested yet | validation | no (message says to ingest it) |
| no captions, video unavailable | validation | no |
| embedding disabled (oEmbed 401) | permission | no |
| `RequestBlocked` / `IpBlocked` | permission | no |
| network timeout, YouTube server error | transient | yes |

An empty search result is a success with no hits, not an error.

Exception: a missing or wrongly typed argument is rejected by `mcp` before the
tool runs, so it has no `errorCategory`. Its message names the argument.

`internal` (not retryable) covers our own failures, such as a corrupt file.

## Acceptance criteria
- Claude Code lists the server under `/mcp` with three tools and the catalogue resource
- Each description says when to use the tool, its inputs, its limits and when to use another
- `read_transcript` returns the gold text and pages long transcripts, staying
  well under `MAX_MCP_OUTPUT_TOKENS` (about 25k); the reply says which part it
  is and how much is left
- `read_transcript` never downloads
- `search_transcripts` is case-insensitive, returns video id, segment index,
  start and text, with a cap on the number of hits
- Every row of the error table has a test
- In Claude Code, a manual check shows Claude choosing the right tool and
  reacting correctly to a validation, a transient and a permission error
- No test calls YouTube or reads `data/`

## Tasks
- [x] Add dependency `mcp[cli]` (mcp 2.x: `MCPServer`)
- [x] Fix the hidden `.venv` problem so the server starts
- [x] `read_transcript` without pagination, annotated as read-only
- [x] Structured error model and mapping
- [x] `ingest_video`
- [ ] `search_transcripts`
- [ ] Pagination for `read_transcript`
- [ ] Catalogue resource
- [ ] Tool descriptions, then the manual check in Claude Code
