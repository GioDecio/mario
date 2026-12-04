"""Builds a video's layers on disk, each from the one before; the only module doing file I/O."""

from pathlib import Path

from mario import bronze
from mario.config import Settings
from mario.gold import format_compact
from mario.models import Transcript, validate_video_id
from mario.silver import build_silver


def ingest_video(video_id: str, settings: Settings) -> Transcript:
    """Create the video's missing layers and return the silver document.

    Existing layers are kept, unless an earlier one has just been rewritten.
    """
    validate_video_id(video_id)
    bronze_written = _ensure_bronze(video_id, settings)
    silver_written = _ensure_silver(video_id, settings, stale=bronze_written)
    _ensure_gold(video_id, settings, stale=silver_written)
    return load_silver(video_id, settings)


def load_silver(video_id: str, settings: Settings) -> Transcript:
    """Read the video's silver document; raises FileNotFoundError if not ingested."""
    validate_video_id(video_id)
    return Transcript.model_validate_json(_silver_path(video_id, settings).read_bytes())


def load_gold(video_id: str, settings: Settings) -> str:
    """Read the video's gold text; raises FileNotFoundError if not ingested."""
    validate_video_id(video_id)
    return _gold_path(video_id, settings).read_text(encoding="utf-8")


def _ensure_bronze(video_id: str, settings: Settings) -> bool:
    """Download the source replies if either is missing; return whether it did."""
    captions_file = _captions_path(video_id, settings)
    oembed_file = _oembed_path(video_id, settings)
    if captions_file.exists() and oembed_file.exists():
        return False
    # oEmbed first: it is cheap, and fails when embedding is disabled.
    oembed = bronze.fetch_oembed(video_id)
    captions = bronze.fetch_captions(video_id)
    _write(oembed_file, oembed)
    _write(captions_file, captions)
    return True


def _ensure_silver(video_id: str, settings: Settings, *, stale: bool) -> bool:
    """Build silver from bronze if missing or stale; return whether it did."""
    silver_file = _silver_path(video_id, settings)
    if silver_file.exists() and not stale:
        return False
    transcript = build_silver(
        video_id,
        _captions_path(video_id, settings).read_bytes(),
        _oembed_path(video_id, settings).read_bytes(),
    )
    _write(silver_file, transcript.model_dump_json(indent=2).encode())
    return True


def _ensure_gold(video_id: str, settings: Settings, *, stale: bool) -> None:
    """Build gold from silver if missing or stale."""
    gold_file = _gold_path(video_id, settings)
    if gold_file.exists() and not stale:
        return
    _write(gold_file, format_compact(load_silver(video_id, settings)).encode())


def _captions_path(video_id: str, settings: Settings) -> Path:
    return settings.bronze_dir / "captions" / f"{video_id}.json"


def _oembed_path(video_id: str, settings: Settings) -> Path:
    return settings.bronze_dir / "oembed" / f"{video_id}.json"


def _silver_path(video_id: str, settings: Settings) -> Path:
    return settings.silver_dir / f"{video_id}.json"


def _gold_path(video_id: str, settings: Settings) -> Path:
    return settings.gold_dir / f"{video_id}.txt"


def _write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
