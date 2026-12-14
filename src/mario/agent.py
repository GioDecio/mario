import anthropic
from mcp import Client

from mario.config import get_settings
from mario.hooks import check_ingest
from mario.mcp_client import server_parameters, to_anthropic_tool
from mario.models import AgentSession
from mario.prompts import SYSTEM_PROMPT


async def run_agent(
    message: str, client: anthropic.AsyncAnthropic, session: AgentSession | None = None
) -> str:
    """Send one user message to Claude and return its final text answer."""

    settings = get_settings()
    if session is None:
        session = AgentSession()
    if session.awaiting_confirmation and message.lower() == "yes":
        session.ingest_count = 0

    session.awaiting_confirmation = False

    messages = session.messages
    messages.append({"role": "user", "content": message})

    async with Client(server_parameters()) as mcp:
        result = await mcp.list_tools()
        tools = [to_anthropic_tool(tool) for tool in result.tools]
        for _ in range(settings.agent_max_turns):
            response = await client.messages.create(
                max_tokens=settings.agent_max_tokens,
                messages=messages,
                model=settings.agent_model,
                tools=tools,
                system=SYSTEM_PROMPT,
            )
            if response.stop_reason == "end_turn":
                messages.append({"role": "assistant", "content": response.content})
                return "".join(
                    block.text for block in response.content if block.type == "text"
                )
            elif response.stop_reason == "tool_use":
                messages.append({"role": "assistant", "content": response.content})
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        if block.name == "ingest_video":
                            ingest_hook = check_ingest(session, settings)
                            if ingest_hook is not None:
                                tool_results.append(
                                    {
                                        "type": "tool_result",
                                        "tool_use_id": block.id,
                                        "content": ingest_hook.model_dump_json(),
                                        "is_error": True,
                                    }
                                )
                                continue

                        call_result = await mcp.call_tool(block.name, block.input)
                        if block.name == "ingest_video" and not call_result.is_error:
                            session.ingest_count += 1

                        tool_results.append(
                            {
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": call_result.content[0].text,
                                "is_error": call_result.is_error,
                            }
                        )
                messages.append({"role": "user", "content": tool_results})

            else:
                raise RuntimeError(f"Unexpected stop_reason: {response.stop_reason}")

        raise RuntimeError(f"Agent did not finish in {settings.agent_max_turns} turns")
