from __future__ import annotations

import os
from pathlib import Path

from pydantic import BaseModel, Field


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _bool_from_env(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


class Settings(BaseModel):
    app_name: str = "Atlas MDR Automation Lab"
    database_path: str = Field(
        default_factory=lambda: os.getenv("ATLAS_DB_PATH", str(PROJECT_ROOT / "data" / "atlas.db"))
    )
    playbooks_path: str = Field(
        default_factory=lambda: os.getenv("ATLAS_PLAYBOOKS_PATH", str(PROJECT_ROOT / "playbooks"))
    )
    sample_alerts_path: str = Field(
        default_factory=lambda: os.getenv(
            "ATLAS_SAMPLE_ALERTS_PATH", str(PROJECT_ROOT / "sample_alerts")
        )
    )
    cloud_enabled: bool = Field(default_factory=lambda: _bool_from_env("ATLAS_CLOUD_ENABLED", False))
    require_cloud_confirmation: bool = Field(
        default_factory=lambda: _bool_from_env("ATLAS_REQUIRE_CLOUD_CONFIRMATION", True)
    )
    ollama_base_url: str = Field(
        default_factory=lambda: os.getenv("ATLAS_OLLAMA_BASE_URL", "http://localhost:11434")
    )
    ollama_model: str = Field(default_factory=lambda: os.getenv("ATLAS_OLLAMA_MODEL", "llama3.1"))
