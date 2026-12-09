# Current story

@stories/03-mcp-server.md

Resume here: story 03, agent loop. Done: step 1 (minimal loop in agent.py, tried by hand) and step a (mcp_client.py lists the server tools). Next: step b (convert MCP tools to Anthropic format, pass `tools=`, run_agent becomes async with one MCP connection), then c (tool_use branch), then d (tests with mocked clients).
