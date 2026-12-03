# 06: Our own MCP client and agent loop

**Status:** not started (rough)
**Exam domains:** agentic architecture and orchestration; tool design and MCP integration

As a user, I ask a question about an interview to our app; the app connects to
the `mario` MCP server, gives its tools to Claude via the API, and runs the tool
calls Claude asks for until Claude answers.

## Acceptance criteria
- The client connects to the server, lists its tools and calls them
- Tools from the MCP server are passed to Claude in the API request
- The loop stops when Claude returns a final answer, with a cap on iterations
- No test calls the Anthropic API
