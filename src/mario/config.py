"""Where the app keeps its data: one root folder, with a folder per pipeline layer."""

from functools import cache
from pathlib import Path
from typing import Any

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# src/mario/config.py -> project root, so paths do not depend on the working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
LAYERS = ("bronze", "silver", "gold")


class Settings(BaseSettings):
    """App settings, read from MARIO_* environment variables or .env, else defaults.

    Each layer folder defaults to `data_dir/<layer>` and can be set on its own,
    e.g. MARIO_GOLD_DIR.
    """

    # .env is shared with other tools: ignore their keys, and never echo values.
    model_config = SettingsConfigDict(
        env_prefix="MARIO_",
        env_file=".env",
        extra="ignore",
        hide_input_in_errors=True,
    )

    data_dir: Path = PROJECT_ROOT / "data"
    bronze_dir: Path
    silver_dir: Path
    gold_dir: Path
    agent_max_turns: int = 10
    agent_max_ingest: int = 5

    agent_model: str = "claude-sonnet-5-5"
    agent_max_tokens: int = 4096

    @model_validator(mode="before")
    @classmethod
    def _default_layer_dirs(cls, values: dict[str, Any]) -> dict[str, Any]:
        root = Path(values.get("data_dir", cls.model_fields["data_dir"].default))
        for layer in LAYERS:
            values.setdefault(f"{layer}_dir", root / layer)
        return values


@cache
def get_settings() -> Settings:
    """Return the settings, read once and then reused."""
    return Settings()
