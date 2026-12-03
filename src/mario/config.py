"""Tells the app where transcripts live: a project folder by default, or MARIO_VIDEOS_DIR."""

from functools import cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# src/mario/config.py -> project root, so paths do not depend on the working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """App settings, read from MARIO_* environment variables or .env, else defaults."""

    model_config = SettingsConfigDict(env_prefix="MARIO_", env_file=".env")

    videos_dir: Path = PROJECT_ROOT / "data" / "transcripts"


@cache
def get_settings() -> Settings:
    """Return the settings, read once and then reused."""
    return Settings()
