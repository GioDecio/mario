from unittest.mock import MagicMock, patch

from main import fetch_transcript


def _make_segment(text, start, duration):
    seg = MagicMock()
    seg.text = text
    seg.start = start
    seg.duration = duration
    return seg


def test_fetch_transcript_returns_segments():
    fake_segments = [
        _make_segment("Hello there.", 0.0, 3.5),
        _make_segment("Great to be here.", 3.5, 2.1),
    ]
    mock_transcript = MagicMock()
    mock_transcript.__iter__ = MagicMock(return_value=iter(fake_segments))

    with patch("main.YouTubeTranscriptApi") as MockApi:
        MockApi.return_value.fetch.return_value = fake_segments
        result = fetch_transcript("fake_video_id")

    assert len(result) == 2
    assert result[0]["text"] == "Hello there."
    assert result[0]["start"] == 0.0
    assert result[0]["duration"] == 3.5


def test_fetch_transcript_raises_on_unavailable():
    from youtube_transcript_api import TranscriptsDisabled

    with patch("main.YouTubeTranscriptApi") as MockApi:
        MockApi.return_value.fetch.side_effect = TranscriptsDisabled("fake_video_id")
        try:
            fetch_transcript("fake_video_id")
            assert False, "Should have raised SystemExit"
        except SystemExit:
            pass
