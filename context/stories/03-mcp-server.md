# 03: MCP server over the saved transcripts

**Status:** paused (waiting for story 02)
**Exam domains:** tool design and MCP integration; context management (agentic retrieval)

As a user, in Claude Code I can ask questions about the content of saved
interviews (summaries, what a guest said, which interviews mention X).
No speaking-time arithmetic here: that belongs to story 04.

## Acceptance criteria
- Claude Code lists the server under `/mcp` with three tools
- `list_transcripts` returns the video ids in `data/transcripts/`
- `read_transcript` returns a compact transcript, one line per segment: `[index] start text`
- `search_transcripts` finds a keyword (case-insensitive) across all transcripts and
  returns video id, segment index, start and text, with a cap on the number of hits
- No test calls YouTube or reads `data/`

## Tasks
- [x] Add dependency `mcp[cli]` (mcp 2.x: `MCPServer`, formerly FastMCP)
- [x] `format_compact(segments)` in `src/mario/transcript.py`
- [ ] `src/mario/mcp_server.py` with `MCPServer`: `list_transcripts`, `read_transcript` (done),
      `search_transcripts`
- [ ] Tool descriptions written for the model (when to use each tool)
- [ ] Tests calling the tool functions directly with a `tmp_path` folder
- [ ] Register the server in `.mcp.json` and try it on the saved transcripts
