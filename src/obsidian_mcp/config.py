from __future__ import annotations

from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="OBSIDIAN_MCP_", env_file=".env", extra="ignore")

    vault_path: Path = Field(default=Path("./vault"))
    data_path: Path = Field(default=Path("./data"))
    recent_message_limit: int = Field(default=20, ge=1, le=100)
    protected_directories: tuple[str, ...] = (".obsidian", ".stfolder", ".stversions")
    default_model: str = "opus-4.6"
    copilot_model: str | None = None
    copilot_config_dir: Path | None = None

    @field_validator("vault_path", "data_path", mode="before")
    @classmethod
    def _expand_path(cls, value: object) -> Path:
        if isinstance(value, Path):
            return value.expanduser().resolve()
        if isinstance(value, str) and value.strip():
            return Path(value).expanduser().resolve()
        raise ValueError("path must be provided")

    def ensure_directories(self) -> None:
        self.vault_path.mkdir(parents=True, exist_ok=True)
        self.data_path.mkdir(parents=True, exist_ok=True)

    @property
    def database_path(self) -> Path:
        return self.data_path / "obsidian_mcp.db"

    @property
    def database_url(self) -> str:
        return f"sqlite+aiosqlite:///{self.database_path.as_posix()}"

    @property
    def selected_model(self) -> str:
        if self.copilot_model is not None:
            return self.copilot_model
        return self.default_model
