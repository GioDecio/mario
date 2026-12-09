import anthropic

from mario.config import get_settings


def run_agent(message: str, client: anthropic.Anthropic) -> str:
    """Send one user message to Claude and return its final text answer."""
    settings = get_settings()
    messages: list[anthropic.types.MessageParam] = [
        {"role": "user", "content": message}
    ]
    while True:
        response = client.messages.create(
            max_tokens=settings.agent_max_tokens,
            messages=messages,
            model=settings.agent_model,
        )
        if response.stop_reason == "end_turn":
            return "".join(
                block.text for block in response.content if block.type == "text"
            )
        raise RuntimeError(f"Unexpected stop_reason: {response.stop_reason}")
