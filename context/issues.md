# Issues

Bugs and clean-ups found outside a story. Pick them into a story when working
on the same code; remove them here once fixed.

## Open

### `.venv` keeps getting the macOS "hidden" flag
Found 2026-12-04. `python -c "import mario"` fails, and probably the MCP server
does too. Tests are unaffected (`pythonpath` in `pyproject.toml`). Cause unknown.
Needed for story 03.

### Only English captions are fetched
Found 2026-12-04. `src/mario/bronze.py`, `fetch_captions`: the library defaults
to `en`, so interviews in other languages fail.

### An interrupted write is never repaired
Found by design review, 2026-12-04. `src/mario/pipeline.py`, `_write`.
A half-written file exists, so it is not rebuilt. Fix: write to a temporary file
and rename it.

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
