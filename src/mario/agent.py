import anthropic
from mcp import Client

from mario.config import get_settings
from mario.mcp_client import server_parameters, to_anthropic_tool


async def run_agent(message: str, client: anthropic.AsyncAnthropic) -> str:
    """Send one user message to Claude and return its final text answer."""

    settings = get_settings()
    messages: list[anthropic.types.MessageParam] = [
        {"role": "user", "content": message}
    ]

    async with Client(server_parameters()) as mcp:
        result = await mcp.list_tools()
        tools = [to_anthropic_tool(tool) for tool in result.tools]
        while True:
            response = await client.messages.create(
                max_tokens=settings.agent_max_tokens,
                messages=messages,
                model=settings.agent_model,
                tools=tools,
            )
            if response.stop_reason == "end_turn":
                return "".join(
                    block.text for block in response.content if block.type == "text"
                )
            raise RuntimeError(f"Unexpected stop_reason: {response.stop_reason}")
