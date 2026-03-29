from __future__ import annotations

from pathlib import Path

import pytest

from obsidian_mcp.config import AppSettings


def test_selected_model_uses_default(tmp_path: Path) -> None:
    settings = AppSettings(vault_path=tmp_path / "vault", data_path=tmp_path / "data")

    assert settings.selected_model == "opus-4.6"


def test_selected_model_prefers_copilot_model(tmp_path: Path) -> None:
    settings = AppSettings(
        vault_path=tmp_path / "vault",
        data_path=tmp_path / "data",
        copilot_model="gpt-5",
    )

    assert settings.selected_model == "gpt-5"


def test_ensure_directories_and_database_properties(tmp_path: Path) -> None:
    settings = AppSettings(vault_path=tmp_path / "vault", data_path=tmp_path / "data")

    settings.ensure_directories()

    assert settings.vault_path.is_dir()
    assert settings.data_path.is_dir()
    assert settings.database_path == settings.data_path / "obsidian_mcp.db"
    assert settings.database_url.endswith("obsidian_mcp.db")


def test_invalid_path_value_raises() -> None:
    with pytest.raises(ValueError, match="path must be provided"):
        AppSettings.model_validate({"vault_path": "", "data_path": "./data"})
