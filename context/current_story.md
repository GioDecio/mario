# Current story

@stories/03-mcp-server.md

Resume here: story 03, agent loop. Done: steps 1, a, b, c, d and is_error passed to Claude (5 tests in tests/test_agent.py). Next: cap on loop turns (a failing transient tool must not loop forever), then a system prompt telling Claude how to react to each errorCategory, then the ingest cap hook.
