import json
from unittest.mock import MagicMock, patch

from main import attribute_speakers


def test_attribute_speakers_returns_structured_segments():
    transcript = [
        {"text": "Thank you for being here.", "start": 0.0, "duration": 3.0},
        {"text": "Great to be here.", "start": 3.0, "duration": 2.5},
    ]
    fake_response_content = json.dumps(
        [
            {
                "speaker": "Jon Stewart",
                "start": 0.0,
                "duration": 3.0,
                "text": "Thank you for being here.",
            },
            {
                "speaker": "Guest",
                "start": 3.0,
                "duration": 2.5,
                "text": "Great to be here.",
            },
        ]
    )
    mock_message = MagicMock()
    mock_message.content = [MagicMock(text=fake_response_content)]

    with patch("main.Anthropic") as MockAnthropic:
        mock_client = MagicMock()
        MockAnthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_message
        result = attribute_speakers(transcript, "Jon Stewart")

    assert len(result) == 2
    assert result[0]["speaker"] == "Jon Stewart"
    assert result[1]["speaker"] == "Guest"
    assert result[0]["start"] == 0.0
    assert result[1]["duration"] == 2.5


def test_attribute_speakers_exits_on_invalid_json():
    transcript = [{"text": "Hello.", "start": 0.0, "duration": 1.0}]
    mock_message = MagicMock()
    mock_message.content = [MagicMock(text="not valid json")]

    with patch("main.Anthropic") as MockAnthropic:
        mock_client = MagicMock()
        MockAnthropic.return_value = mock_client
        mock_client.messages.create.return_value = mock_message
        try:
            attribute_speakers(transcript, "Jon Stewart")
            assert False, "Should have raised SystemExit"
        except SystemExit:
            pass
