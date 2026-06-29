import json
from unittest.mock import MagicMock, patch

import pytest

from transcript_fetcher import (
    SerpApiTranscriptFetcher,
    YouTubeTranscriptFetcher,
    get_fetcher,
)


def _make_segment(text, start, duration):
    seg = MagicMock()
    seg.text = text
    seg.start = start
    seg.duration = duration
    return seg


# --- YouTubeTranscriptFetcher ---


def test_youtube_fetcher_returns_segments(tmp_path, monkeypatch):
    monkeypatch.setattr("transcript_fetcher.CACHE_DIR", tmp_path)
    fake_segments = [
        _make_segment("Hello there.", 0.0, 3.5),
        _make_segment("Great to be here.", 3.5, 2.1),
    ]
    with patch("transcript_fetcher.YouTubeTranscriptApi") as MockApi:
        MockApi.return_value.fetch.return_value = fake_segments
        fetcher = YouTubeTranscriptFetcher()
        result = fetcher.fetch("fake_video_id")

    assert len(result) == 2
    assert result[0] == {"text": "Hello there.", "start": 0.0, "duration": 3.5}


def test_youtube_fetcher_uses_cache(tmp_path, monkeypatch):
    monkeypatch.setattr("transcript_fetcher.CACHE_DIR", tmp_path)
    cached = [{"text": "Cached.", "start": 0.0, "duration": 1.0}]
    (tmp_path / "cached_video.json").write_text(json.dumps(cached))

    with patch("transcript_fetcher.YouTubeTranscriptApi") as MockApi:
        fetcher = YouTubeTranscriptFetcher()
        result = fetcher.fetch("cached_video")
        MockApi.assert_not_called()

    assert result == cached


def test_youtube_fetcher_raises_on_unavailable(tmp_path, monkeypatch):
    monkeypatch.setattr("transcript_fetcher.CACHE_DIR", tmp_path)
    from youtube_transcript_api import TranscriptsDisabled

    with patch("transcript_fetcher.YouTubeTranscriptApi") as MockApi:
        MockApi.return_value.fetch.side_effect = TranscriptsDisabled("fake_video_id")
        fetcher = YouTubeTranscriptFetcher()
        with pytest.raises(ValueError, match="Transcript not available"):
            fetcher.fetch("fake_video_id")


# --- SerpApiTranscriptFetcher ---


def test_serpapi_fetcher_returns_segments(tmp_path, monkeypatch):
    monkeypatch.setattr("transcript_fetcher.CACHE_DIR", tmp_path)
    fake_response = {
        "transcript": [
            {"snippet": "Hi there.", "start_ms": 0},
            {"snippet": "Welcome.", "start_ms": 2500},
        ]
    }
    with patch("transcript_fetcher.requests.get") as mock_get:
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = fake_response
        fetcher = SerpApiTranscriptFetcher(api_key="test_key")
        result = fetcher.fetch("some_video_id")

    assert len(result) == 2
    assert result[0] == {"text": "Hi there.", "start": 0.0, "duration": 2.5}
    assert result[1] == {"text": "Welcome.", "start": 2.5, "duration": 3.0}


def test_serpapi_fetcher_raises_on_error(tmp_path, monkeypatch):
    monkeypatch.setattr("transcript_fetcher.CACHE_DIR", tmp_path)
    with patch("transcript_fetcher.requests.get") as mock_get:
        mock_get.return_value.status_code = 403
        mock_get.return_value.text = "Forbidden"
        fetcher = SerpApiTranscriptFetcher(api_key="bad_key")
        with pytest.raises(ValueError, match="SerpAPI error"):
            fetcher.fetch("some_video_id")


def test_serpapi_fetcher_raises_when_no_transcript(tmp_path, monkeypatch):
    monkeypatch.setattr("transcript_fetcher.CACHE_DIR", tmp_path)
    with patch("transcript_fetcher.requests.get") as mock_get:
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {}
        fetcher = SerpApiTranscriptFetcher(api_key="test_key")
        with pytest.raises(ValueError, match="No transcript"):
            fetcher.fetch("some_video_id")


# --- factory ---


def test_get_fetcher_free():
    assert isinstance(get_fetcher("free"), YouTubeTranscriptFetcher)


def test_get_fetcher_serpapi():
    with patch("transcript_fetcher.settings") as mock_settings:
        mock_settings.serpapi_key = "key123"
        fetcher = get_fetcher("serpapi")
    assert isinstance(fetcher, SerpApiTranscriptFetcher)


def test_get_fetcher_unknown_defaults_to_free():
    assert isinstance(get_fetcher("unknown_provider"), YouTubeTranscriptFetcher)
