# 03: MCP server over the saved transcripts

**Status:** paused (waiting for story 02)
**Exam domains:** tool design and MCP integration; context management (agentic retrieval)

As a user, in Claude Code I can ask questions about the content of saved
interviews (summaries, what a guest said, which interviews mention X).
No speaking-time arithmetic here: that belongs to story 04.

## Acceptance criteria
- Claude Code lists the server under `/mcp` with three tools
- `list_transcripts` returns the saved videos (from `Settings.videos_dir`)
- `read_transcript` returns a compact transcript, one line per segment: `[index] start text`
- `search_transcripts` finds a keyword (case-insensitive) across all transcripts and
  returns video id, segment index, start and text, with a cap on the number of hits
- `read_transcript` pages long transcripts (e.g. by minute range) so one call
  stays well under Claude Code's MCP output limit (`MAX_MCP_OUTPUT_TOKENS`,
  about 25k tokens by default); the reply says which part it is and how much
  is left
- No test calls YouTube or reads `data/`

## Tasks
- [x] Add dependency `mcp[cli]` (mcp 2.x: `MCPServer`, formerly FastMCP)
- [x] `format_compact(segments)` in `src/mario/transcript.py`
- [ ] `src/mario/mcp_server.py` with `MCPServer`: `list_transcripts`, `read_transcript` (done),
      `search_transcripts`
- [ ] Pagination for `read_transcript`; the 29-minute `xdmdGTrJ2nI` is already
      close to the limit
- [ ] Tool descriptions written for the model (when to use each tool)
- [ ] Tests calling the tool functions directly with a `tmp_path` folder
- [ ] Register the server in `.mcp.json` and try it on the saved transcripts
