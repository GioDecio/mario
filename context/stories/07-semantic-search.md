# 07: Semantic search inside `search_transcripts`

**Status:** not started (rough; after story 03)
**Exam domains:** context management and reliability; tool design and MCP integration

As a user, in Claude Code I can find passages by meaning, not only by exact
words: "prices going up" also finds segments about inflation.

## Design notes
- Same tool name, description and output as the keyword version: for Claude
  nothing changes, the retrieval engine is an internal detail
- Chunking: caption snippets last 2–5 s, too short to carry meaning; embed
  windows of about 30–60 s, keeping the first segment index of each window
- Embeddings: Voyage AI (external, API key) or a local model (heavy dependency);
  decide before starting, both need approval
- Index: in memory or a file next to `data/videos/`; no vector database for a
  handful of videos
- Possibly hybrid: keyword hits first, semantic hits after

## Acceptance criteria
- A query with no shared words finds the relevant passage in a saved transcript
- Results keep video id, segment index, start and text, with a cap on hits
- No test calls the embedding service: it is faked
