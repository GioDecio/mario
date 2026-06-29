from unittest.mock import patch

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)

FAKE_SEGMENTS = [{"text": "Hello.", "start": 0.0, "duration": 2.0}]


def test_transcript_endpoint_uses_free_by_default(tmp_path, monkeypatch):
    monkeypatch.setattr("transcript_fetcher.CACHE_DIR", tmp_path)
    with patch(
        "transcript_fetcher.YouTubeTranscriptFetcher._fetch_remote",
        return_value=FAKE_SEGMENTS,
    ):
        response = client.get(
            "/transcript", params={"video_id": "vid1", "interviewer_name": "Alice"}
        )
    assert response.status_code == 200


def test_transcript_endpoint_accepts_serpapi_provider(tmp_path, monkeypatch):
    monkeypatch.setattr("transcript_fetcher.CACHE_DIR", tmp_path)
    with patch(
        "transcript_fetcher.SerpApiTranscriptFetcher._fetch_remote",
        return_value=FAKE_SEGMENTS,
    ):
        response = client.get(
            "/transcript",
            params={
                "video_id": "vid2",
                "interviewer_name": "Alice",
                "provider": "serpapi",
            },
        )
    assert response.status_code == 200


def test_transcript_endpoint_422_on_fetch_error(tmp_path, monkeypatch):
    monkeypatch.setattr("transcript_fetcher.CACHE_DIR", tmp_path)
    with patch(
        "transcript_fetcher.YouTubeTranscriptFetcher._fetch_remote",
        side_effect=ValueError("blocked"),
    ):
        response = client.get(
            "/transcript", params={"video_id": "vid3", "interviewer_name": "Alice"}
        )
    assert response.status_code == 422
