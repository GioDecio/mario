# Issues

Bugs and clean-ups found outside a story. Pick them into a story when working
on the same code; remove them here once fixed.

## Open

### Empty caption snippets break the whole fetch
Found by code review, 2026-12-03. `src/mario/bronze.py`, `_fetch_from_youtube`; fixed by the silver task.
A snippet with empty or whitespace-only text fails `TranscriptSegment`
validation, and `GET /transcript/{id}` returns 500. Fix: skip such snippets.

### MCP tool errors are not written for the model
Found by code review, 2026-12-03. `src/mario/mcp_server.py`, `read_transcript` (being rewritten in story 02).
On a missing transcript the tool silently downloads from YouTube; on failure the
raw library error goes back to Claude. Fix: errors say what happened and what to
do; the tool description says whether a missing transcript is fetched.
Natural fit: story 03 (MCP server).

### Template leftovers in packaging
Found by code review, 2026-12-03. `src/mario/__init__.py`, `pyproject.toml`.
`main()` prints "Hello from mario!" and is exposed as the `mario` script; the
description is "Add your description here". Fix: remove both, set a description.
