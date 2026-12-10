# Current story

@stories/03-mcp-server.md

Resume here: story 03. Done: agent loop (steps 1, a-d), is_error passed to Claude, turn cap (agent_max_turns), system prompt for tool errors (prompts.py), 72 tests. Next: ingest cap hook with escalation.
Hook design so far: a programmatic check before call_tool, blocking ingest_video after N ingests in a session (N in settings, e.g. agent_max_ingests); the blocked result is an is_error tool_result telling Claude to ask the user to confirm. Keep one tool per video (no ingest_videos list: partial failures break the error shape). Use the prompt too, to ask before big batches, but only the hook guarantees the rule. Open decision: run_agent has no session today (one message, no memory), so the count and the user's confirmation need a session object that survives several messages.
