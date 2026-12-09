import json
from collections.abc import Callable
from typing import Any

import pytest
from mcp import Client
from mcp_types import TextContent
from youtube_transcript_api import IpBlocked

from mario import mcp_server


def parse_failure(text: str) -> dict[str, Any]:
    """Extract the JSON failure from the text `mcp` wraps around a tool error."""
    return json.loads(text[text.index("{") :])


async def call(tool: str, arguments: dict[str, str]) -> tuple[bool, str]:
    async with Client(mcp_server.mcp) as client:
        result = await client.call_tool(tool, arguments)
    content = result.content[0]
    assert isinstance(content, TextContent)
    return result.is_error, content.text


def raises(error: Exception) -> Callable[..., Any]:
    def fail(*_args: Any, **_kwargs: Any) -> Any:
        raise error

    return fail


@pytest.mark.anyio
async def test_read_transcript_reports_a_missing_video_as_validation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(mcp_server, "load_gold", raises(FileNotFoundError()))

    is_error, text = await call("read_transcript", {"video_id": "dQw4w9WgXcQ"})

    assert is_error
    failure = parse_failure(text)
    assert failure["errorCategory"] == "validation"
    assert failure["isRetryable"] is False
    assert "ingest_video" in failure["message"]


@pytest.mark.anyio
async def test_ingest_video_reports_a_block_as_permission(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(mcp_server, "pl_ingest_video", raises(IpBlocked("dQw4w9WgXcQ")))

    is_error, text = await call("ingest_video", {"video_id": "dQw4w9WgXcQ"})

    assert is_error
    assert parse_failure(text)["errorCategory"] == "permission"


@pytest.mark.anyio
async def test_tools_keep_their_name_and_parameter_after_decoration() -> None:
    async with Client(mcp_server.mcp) as client:
        tools = {tool.name: tool for tool in (await client.list_tools()).tools}

    assert set(tools) == {"read_transcript", "ingest_video"}
    assert "video_id" in tools["read_transcript"].input_schema["properties"]
