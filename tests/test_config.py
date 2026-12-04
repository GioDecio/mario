from pathlib import Path

import pytest

from mario.config import PROJECT_ROOT, Settings


@pytest.fixture(autouse=True)
def no_env_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep the developer's MARIO_* variables out of these tests."""
    for name in ("DATA_DIR", "BRONZE_DIR", "SILVER_DIR", "GOLD_DIR"):
        monkeypatch.delenv(f"MARIO_{name}", raising=False)


def test_default_data_dir_is_under_project_root() -> None:
    settings = Settings(_env_file=None)

    assert settings.data_dir == PROJECT_ROOT / "data"


def test_layer_dirs_default_to_data_dir_subfolders(tmp_path: Path) -> None:
    settings = Settings(_env_file=None, data_dir=tmp_path)

    assert settings.bronze_dir == tmp_path / "bronze"
    assert settings.silver_dir == tmp_path / "silver"
    assert settings.gold_dir == tmp_path / "gold"


def test_data_dir_from_environment_moves_every_layer(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("MARIO_DATA_DIR", str(tmp_path))

    settings = Settings(_env_file=None)

    assert settings.data_dir == tmp_path
    assert settings.silver_dir == tmp_path / "silver"


def test_one_layer_can_be_overridden(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("MARIO_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("MARIO_GOLD_DIR", str(tmp_path / "elsewhere"))

    settings = Settings(_env_file=None)

    assert settings.gold_dir == tmp_path / "elsewhere"
    assert settings.bronze_dir == tmp_path / "data" / "bronze"


def test_other_keys_in_env_file_are_ignored(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("SOME_OTHER_API_KEY=fake\n")

    Settings(_env_file=env_file)
