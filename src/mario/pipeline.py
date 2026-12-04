"""Builds a video's layers on disk, each from the one before; the only module doing file I/O."""

from pathlib import Path

from mario import bronze
from mario.config import Settings
from mario.gold import format_compact
from mario.models import Transcript, validate_video_id
from mario.silver import build_silver


def build(video_id: str, settings: Settings) -> None:
    """Create whichever layers of the video are missing; existing ones are kept."""
    validate_video_id(video_id)
    captions_file = settings.bronze_dir / "captions" / f"{video_id}.json"
    oembed_file = settings.bronze_dir / "oembed" / f"{video_id}.json"
    silver_file = _silver_path(video_id, settings)
    gold_file = settings.gold_dir / f"{video_id}.txt"

    if not (captions_file.exists() and oembed_file.exists()):
        # oEmbed first: it is cheap, and fails when embedding is disabled.
        oembed = bronze.fetch_oembed(video_id)
        captions = bronze.fetch_captions(video_id)
        _write(oembed_file, oembed)
        _write(captions_file, captions)

    if not silver_file.exists():
        transcript = build_silver(
            video_id, captions_file.read_bytes(), oembed_file.read_bytes()
        )
        _write(silver_file, transcript.model_dump_json(indent=2).encode())

    if not gold_file.exists():
        _write(gold_file, format_compact(load_silver(video_id, settings)).encode())


def load_silver(video_id: str, settings: Settings) -> Transcript:
    validate_video_id(video_id)
    return Transcript.model_validate_json(_silver_path(video_id, settings).read_bytes())


def _silver_path(video_id: str, settings: Settings) -> Path:
    return settings.silver_dir / f"{video_id}.json"


def _write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
