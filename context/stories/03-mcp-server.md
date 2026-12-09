# 03: Multi-tool agent with structured errors and escalation

**Status:** in progress
**Exam exercise:** 1, build a multi-tool agent with escalation logic (section 8)
**Exam domains:** agentic architecture and orchestration; tool design and MCP
integration; context management and reliability

As a user, I can ingest interviews and ask questions about saved ones. When
something fails, the agent knows whether to retry, fix its input or tell me.
When a rule stops an action, it escalates to me instead of failing.
No speaking-time arithmetic here.

## Tools
| Name | Does | Writes |
|---|---|---|
| `ingest_video` | calls the pipeline for one video | yes |
| `read_transcript` | gold text of one video | no |
| `get_video_info` | metadata of one saved video, no text | no |

`read_transcript` and `get_video_info` are deliberately close: their
descriptions must make Claude pick the right one.

## Error shape
Every failing tool call is marked as an error and carries:
- `errorCategory`: `transient`, `validation` or `permission`
- `isRetryable`: boolean
- `message`: what happened and what to do next, with no secrets or raw traces

| Case | Category | Retryable |
|---|---|---|
| malformed video id | validation | no |
| video not ingested yet | validation | no (message says to ingest it) |
| no captions, video unavailable | validation | no |
| embedding disabled (oEmbed 401) | permission | no |
| `RequestBlocked` / `IpBlocked` | permission | no |
| network timeout, YouTube server error | transient | yes |

Exception: a missing or wrongly typed argument is rejected by `mcp` before the
tool runs, so it has no `errorCategory`. Its message names the argument.

`internal` (not retryable) covers our own failures, such as a corrupt file.

## Acceptance criteria
- Claude Code lists the server under `/mcp` with the three tools
- Each description says when to use the tool, its inputs, its limits and when to use another
- `read_transcript` and `get_video_info` never download
- Every row of the error table has a test
- An agent loop of ours calls the tools through the Anthropic SDK and checks
  `stop_reason`: it continues on `tool_use` and answers on `end_turn`
- The agent retries a transient error, fixes its input after a validation
  error, and explains a permission error to the user without retrying
- A programmatic hook intercepts `ingest_video` calls and enforces one
  business rule: after N videos ingested in a session (N in settings), the
  call is blocked and redirected to an escalation, where the agent asks the
  user to confirm before going on
- A message with several requests is split, each part is handled, and the
  answer is one synthesis
- No test calls YouTube, the real Anthropic API or reads `data/`

## Tasks
- [x] Add dependency `mcp[cli]` (mcp 2.x: `MCPServer`)
- [x] Fix the hidden `.venv` problem so the server starts
- [x] `read_transcript`, annotated as read-only
- [x] Structured error model and mapping
- [x] `ingest_video`
- [x] `get_video_info`
- [x] Tool descriptions
- [x] Manual check in Claude Code: right tool, right reaction to a validation, a transient and a permission error
- [ ] Agent loop with `stop_reason`
- [ ] Error handling in the agent, one test per category
- [ ] Ingest cap per session: hook and escalation
- [ ] Multi-request messages
