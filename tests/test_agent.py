from types import SimpleNamespace
from typing import Any, Self
from unittest.mock import AsyncMock

import pytest

from mario import agent
from mario.models import AgentSession
from mario.prompts import SYSTEM_PROMPT


class SnapShotMock(AsyncMock):
    """AsyncMock that records a copy of messages, as they were at call time.

    A plain mock keeps a reference to the list, which the agent mutates later.
    """

    async def __call__(self, **kwargs: Any) -> SimpleNamespace:
        kwargs["messages"] = list(kwargs["messages"])
        return await super().__call__(**kwargs)


def text_block(text: str) -> SimpleNamespace:
    """Build a fake Claude text block."""
    return SimpleNamespace(type="text", text=text)


def tool_use_block(
    block_id: str, name: str, tool_input: dict[str, str]
) -> SimpleNamespace:
    """Build a fake Claude tool_use block."""
    return SimpleNamespace(type="tool_use", id=block_id, name=name, input=tool_input)


def fake_response(stop_reason: str, *blocks: SimpleNamespace) -> SimpleNamespace:
    """Build a fake Claude response with a stop_reason and some content blocks."""
    return SimpleNamespace(stop_reason=stop_reason, content=list(blocks))


def fake_anthropic(*responses: SimpleNamespace) -> SimpleNamespace:
    """Build a fake Anthropic client that returns the given responses in order."""
    create = SnapShotMock(side_effect=list(responses))
    return SimpleNamespace(messages=SimpleNamespace(create=create))


class FakeMcpClient:
    """Stand in for the MCP Client: no subprocess, one tool, canned results."""

    def __init__(self, *results: str, is_error: bool = False) -> None:
        tool = SimpleNamespace(
            name="get_video_info",
            description="Fake tool.",
            input_schema={"type": "object"},
        )
        self.list_tools = AsyncMock(return_value=SimpleNamespace(tools=[tool]))
        self.call_tool = AsyncMock(
            side_effect=[
                SimpleNamespace(content=[text_block(text)], is_error=is_error)
                for text in results
            ]
        )

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        return None


@pytest.mark.anyio
async def test_agent_calls_the_tool_claude_asks_for(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mcp = FakeMcpClient("duration: 60 minutes")
    monkeypatch.setattr(agent, "Client", lambda _params: mcp)
    client = fake_anthropic(
        fake_response(
            "tool_use", tool_use_block("t1", "get_video_info", {"video_id": "abc"})
        ),
        fake_response("end_turn", text_block("It lasts 60 minutes.")),
    )

    answer = await agent.run_agent("How long is abc?", client)

    assert answer == "It lasts 60 minutes."
    mcp.call_tool.assert_awaited_once_with("get_video_info", {"video_id": "abc"})


@pytest.mark.anyio
async def test_agent_sends_the_tool_result_back_to_claude(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mcp = FakeMcpClient("duration: 60 minutes")
    monkeypatch.setattr(agent, "Client", lambda _params: mcp)
    client = fake_anthropic(
        fake_response(
            "tool_use", tool_use_block("t1", "get_video_info", {"video_id": "abc"})
        ),
        fake_response("end_turn", text_block("It lasts 60 minutes.")),
    )

    await agent.run_agent("How long is abc?", client)

    sent = client.messages.create.call_args_list[1].kwargs["messages"]
    assert sent[-1] == {
        "role": "user",
        "content": [
            {
                "type": "tool_result",
                "tool_use_id": "t1",
                "content": "duration: 60 minutes",
                "is_error": False,
            }
        ],
    }


@pytest.mark.anyio
async def test_agent_answers_several_tool_requests_in_one_message(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mcp = FakeMcpClient("info A", "info B")
    monkeypatch.setattr(agent, "Client", lambda _params: mcp)
    client = fake_anthropic(
        fake_response(
            "tool_use",
            tool_use_block("t1", "get_video_info", {"video_id": "a"}),
            tool_use_block("t2", "get_video_info", {"video_id": "b"}),
        ),
        fake_response("end_turn", text_block("Done.")),
    )

    await agent.run_agent("Info on a and b?", client)

    assert mcp.call_tool.await_count == 2
    sent = client.messages.create.call_args_list[1].kwargs["messages"]
    results = sent[-1]["content"]
    assert [r["tool_use_id"] for r in results] == ["t1", "t2"]
    assert [r["content"] for r in results] == ["info A", "info B"]


@pytest.mark.anyio
async def test_agent_keeps_going_when_one_of_two_tools_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mcp = FakeMcpClient("info A", "info B")
    mcp.call_tool.side_effect = [
        SimpleNamespace(content=[text_block("info A")], is_error=True),
        SimpleNamespace(content=[text_block("info B")], is_error=False),
    ]
    monkeypatch.setattr(agent, "Client", lambda _params: mcp)
    client = fake_anthropic(
        fake_response(
            "tool_use",
            tool_use_block("t1", "get_video_info", {"video_id": "a"}),
            tool_use_block("t2", "get_video_info", {"video_id": "b"}),
        ),
        fake_response("end_turn", text_block("Done.")),
    )

    await agent.run_agent("Info on a and b?", client)

    assert mcp.call_tool.await_count == 2
    sent = client.messages.create.call_args_list[1].kwargs["messages"]
    results = sent[-1]["content"]
    assert [r["tool_use_id"] for r in results] == ["t1", "t2"]
    assert [r["content"] for r in results] == ["info A", "info B"]
    assert [r["is_error"] for r in results] == [True, False]


@pytest.mark.anyio
async def test_agent_rejects_an_unexpected_stop_reason(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(agent, "Client", lambda _params: FakeMcpClient())
    client = fake_anthropic(fake_response("max_tokens", text_block("cut off")))

    with pytest.raises(RuntimeError, match="max_tokens"):
        await agent.run_agent("Hello", client)


@pytest.mark.anyio
@pytest.mark.parametrize(
    "category,is_retryable",
    [
        ("transient", "true"),
        ("validation", "false"),
        ("permission", "false"),
        ("internal", "false"),
    ],
)
async def test_agent_flags_a_failing_tool_result_as_an_error(
    category: str,
    is_retryable: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    failure = (
        f'{{"errorCategory": "{category}", "isRetryable": {is_retryable}, '
        '"message": "Testing category error {category}"}'
    )
    mcp = FakeMcpClient(failure, is_error=True)
    monkeypatch.setattr(agent, "Client", lambda _params: mcp)
    client = fake_anthropic(
        fake_response(
            "tool_use", tool_use_block("t1", "get_video_info", {"video_id": "abc"})
        ),
        fake_response("end_turn", text_block("YouTube is unreachable.")),
    )

    await agent.run_agent("How long is abc?", client)

    sent = client.messages.create.call_args_list[1].kwargs["messages"]
    result = sent[-1]["content"][0]
    assert result["is_error"] is True
    assert result["content"] == failure


@pytest.mark.anyio
async def test_agent_stops_after_the_maximum_number_of_turns(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = agent.get_settings().model_copy(update={"agent_max_turns": 2})
    monkeypatch.setattr(agent, "get_settings", lambda: settings)
    monkeypatch.setattr(agent, "Client", lambda _params: FakeMcpClient("info", "info"))
    ask_again = fake_response(
        "tool_use", tool_use_block("t1", "get_video_info", {"video_id": "abc"})
    )
    client = fake_anthropic(ask_again, ask_again)

    with pytest.raises(RuntimeError, match="2 turns"):
        await agent.run_agent("How long is abc?", client)

    assert client.messages.create.await_count == 2


@pytest.mark.anyio
async def test_agent_sends_the_system_prompt_to_claude(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(agent, "Client", lambda _params: FakeMcpClient())
    client = fake_anthropic(fake_response("end_turn", text_block("Hello.")))

    await agent.run_agent("Hi", client)

    assert client.messages.create.call_args.kwargs["system"] == SYSTEM_PROMPT


@pytest.mark.anyio
async def test_agent_blocks_ingest_after_the_cap(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = agent.get_settings().model_copy(update={"agent_max_ingest": 1})
    monkeypatch.setattr(agent, "get_settings", lambda: settings)
    monkeypatch.setattr(agent, "Client", lambda _params: FakeMcpClient("ok"))
    ask_ingest = fake_response(
        "tool_use", tool_use_block("t1", "ingest_video", {"video_id": "abc"})
    )

    final_answer = fake_response("end_turn", text_block("Please confirm."))

    client = fake_anthropic(ask_ingest, ask_ingest, final_answer)
    answer = await agent.run_agent("Ingest video twice", client)
    sent = client.messages.create.call_args_list[2].kwargs["messages"]
    result = sent[-1]["content"][0]
    assert result["is_error"] is True
    assert answer == final_answer.content[0].text
    assert answer == "Please confirm."


@pytest.mark.anyio
async def test_agent_remembers_earlier_messages_in_a_session(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(agent, "Client", lambda _params: FakeMcpClient("ok"))
    session = AgentSession()
    first = fake_response("end_turn", text_block("I saved 5. Save the other 2?"))
    second = fake_response("end_turn", text_block("Done, all 7 saved."))
    client = fake_anthropic(first, second)
    await agent.run_agent("Save my 7 videos", client, session)
    await agent.run_agent("Yes", client, session)
    sent = client.messages.create.call_args_list[1].kwargs["messages"]
    assert {"role": "user", "content": "Save my 7 videos"} in sent
    assert {"role": "assistant", "content": first.content} in sent


@pytest.mark.anyio
async def test_agent_ingests_again_after_the_user_confirms(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = agent.get_settings().model_copy(update={"agent_max_ingest": 1})
    monkeypatch.setattr(agent, "get_settings", lambda: settings)
    session = AgentSession(ingest_count=1, awaiting_confirmation=True)
    monkeypatch.setattr(agent, "Client", lambda _params: FakeMcpClient("ok"))
    ask_ingest = fake_response(
        "tool_use", tool_use_block("t1", "ingest_video", {"video_id": "abc"})
    )
    final_answer = fake_response("end_turn", text_block("Saved."))
    client = fake_anthropic(ask_ingest, final_answer)
    await agent.run_agent("yes", client, session)
    sent = client.messages.create.call_args_list[1].kwargs["messages"]
    result = sent[-1]["content"][0]
    assert result["is_error"] is False
