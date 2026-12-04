# Decisions

Only decisions that still constrain future work, with the reason. Replace an
entry when it changes; history is in git.

- Layers on disk: bronze (source replies), silver (validated `Transcript`),
  gold (text for Claude). Validation only in silver. Maps to S3 prefixes.
- The video id is validated before use: it becomes a file name.
- Do not report `ValueError` as bad input: Pydantic's `ValidationError`
  subclasses it, so a corrupt file would look like the caller's fault.
- Segment `duration` is time on screen and snippets overlap: never sum it.
- `mcp` 2.x: the server class is `MCPServer`, not FastMCP.
- MCP answers questions about content; arithmetic stays in Python. Retrieval is
  agentic (Claude calls tools), no embeddings.
- The speaker analysis schema needs `unknown`, `evidence` and `confidence`
  (story 04): Claude can tell when it cannot attribute a passage.
