import json
from pathlib import Path

import pytest

from mario import pipeline
from mario.config import Settings
from mario.pipeline import ingest_video, load_gold, load_silver

VIDEO_ID = "dQw4w9WgXcQ"
OEMBED = b'{"title": "An interview", "author_name": "A channel"}'
CAPTIONS = json.dumps(
    {
        "snippets": [{"text": "Hello", "start": 0.0, "duration": 1.0}],
        "video_id": VIDEO_ID,
        "language": "English",
        "language_code": "en",
        "is_generated": False,
    }
).encode()


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(_env_file=None, data_dir=tmp_path)


@pytest.fixture
def fake_fetches(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Replace both downloads and record which source was called, in order."""
    calls: list[str] = []

    def oembed(video_id: str) -> bytes:
        calls.append("oembed")
        return OEMBED

    def captions(video_id: str) -> bytes:
        calls.append("captions")
        return CAPTIONS

    monkeypatch.setattr(pipeline.bronze, "fetch_oembed", oembed)
    monkeypatch.setattr(pipeline.bronze, "fetch_captions", captions)
    return calls


def test_ingest_fills_every_layer(settings: Settings, fake_fetches: list[str]) -> None:
    ingest_video(VIDEO_ID, settings)

    bronze = settings.bronze_dir
    assert (bronze / "oembed" / f"{VIDEO_ID}.json").read_bytes() == OEMBED
    assert (bronze / "captions" / f"{VIDEO_ID}.json").read_bytes() == CAPTIONS
    assert load_silver(VIDEO_ID, settings).title == "An interview"
    gold = (settings.gold_dir / f"{VIDEO_ID}.txt").read_text()
    assert gold.startswith("Title: An interview\nChannel: A channel\n")
    assert gold.endswith("[0] 0.0 Hello")
    assert fake_fetches == ["oembed", "captions"]


def test_second_ingest_does_not_fetch(
    settings: Settings, fake_fetches: list[str]
) -> None:
    first = ingest_video(VIDEO_ID, settings)
    second = ingest_video(VIDEO_ID, settings)

    assert first == second == load_silver(VIDEO_ID, settings)
    assert fake_fetches == ["oembed", "captions"]


def test_deleted_silver_is_rebuilt_without_fetching(
    settings: Settings, fake_fetches: list[str]
) -> None:
    ingest_video(VIDEO_ID, settings)
    (settings.silver_dir / f"{VIDEO_ID}.json").unlink()

    ingest_video(VIDEO_ID, settings)

    assert load_silver(VIDEO_ID, settings).channel == "A channel"
    assert fake_fetches == ["oembed", "captions"]


def test_oembed_failure_writes_nothing(
    settings: Settings, fake_fetches: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    def failing(video_id: str) -> bytes:
        raise OSError("embedding disabled")

    monkeypatch.setattr(pipeline.bronze, "fetch_oembed", failing)

    with pytest.raises(OSError):
        ingest_video(VIDEO_ID, settings)

    assert fake_fetches == []
    assert not settings.data_dir.joinpath("bronze").exists()


@pytest.mark.parametrize("bad_id", ["", "short", "../../etc/x", "dQw4w9WgX/Q"])
def test_ingest_rejects_invalid_id(
    settings: Settings, fake_fetches: list[str], bad_id: str
) -> None:
    with pytest.raises(ValueError, match="invalid YouTube video id"):
        ingest_video(bad_id, settings)

    assert fake_fetches == []


def test_deleted_gold_is_rebuilt_without_fetching(
    settings: Settings, fake_fetches: list[str]
) -> None:
    ingest_video(VIDEO_ID, settings)
    gold_file = settings.gold_dir / f"{VIDEO_ID}.txt"
    gold_file.unlink()

    ingest_video(VIDEO_ID, settings)

    assert gold_file.exists()
    assert fake_fetches == ["oembed", "captions"]


def test_rebuilt_silver_also_rebuilds_gold(
    settings: Settings, fake_fetches: list[str]
) -> None:
    ingest_video(VIDEO_ID, settings)
    oembed_file = settings.bronze_dir / "oembed" / f"{VIDEO_ID}.json"
    oembed_file.write_bytes(b'{"title": "A new title", "author_name": "A channel"}')
    (settings.silver_dir / f"{VIDEO_ID}.json").unlink()

    ingest_video(VIDEO_ID, settings)

    gold = (settings.gold_dir / f"{VIDEO_ID}.txt").read_text()
    assert gold.startswith("Title: A new title\n")


def test_load_gold_returns_the_saved_text(
    settings: Settings, fake_fetches: list[str]
) -> None:
    ingest_video(VIDEO_ID, settings)

    assert "[0] 0.0 Hello" in load_gold(VIDEO_ID, settings)


def test_load_gold_never_downloads_or_writes(
    settings: Settings, fake_fetches: list[str]
) -> None:
    with pytest.raises(FileNotFoundError):
        load_gold(VIDEO_ID, settings)

    assert fake_fetches == []
    assert list(settings.data_dir.iterdir()) == []
