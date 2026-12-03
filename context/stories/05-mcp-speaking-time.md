# 05: MCP tool for speaking time (optional)

**Status:** not started (rough)
**Exam domains:** tool design and MCP integration

As a user, in Claude Code I can ask "how much does the host speak in this
interview?": Claude attributes the turns and calls a tool that does the arithmetic.

## Acceptance criteria
- MCP tool `compute_speaking_time(video_id, turns)` reuses the calculation from story 04
- The tool rejects turns with unknown segment indexes, with a message Claude can act on
