from pathlib import Path

import pytest

from mario.config import PROJECT_ROOT, Settings


def test_default_videos_dir_is_under_project_root() -> None:
    settings = Settings()

    assert settings.videos_dir.is_absolute()
    assert settings.videos_dir.is_relative_to(PROJECT_ROOT)


def test_videos_dir_from_environment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("MARIO_VIDEOS_DIR", str(tmp_path))

    assert Settings().videos_dir == tmp_path
