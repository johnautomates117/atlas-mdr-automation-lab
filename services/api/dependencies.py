from __future__ import annotations

from fastapi import Depends

from services.api.config import Settings
from services.privacy.policies import PrivacyPolicy
from services.storage.repositories import AtlasRepository
from services.tools.registry import ToolRegistry, build_default_registry


def get_settings() -> Settings:
    return Settings()


def get_repository(settings: Settings = Depends(get_settings)) -> AtlasRepository:
    repository = AtlasRepository(settings.database_path)
    repository.init()
    return repository


def get_tool_registry(settings: Settings = Depends(get_settings)) -> ToolRegistry:
    policy = PrivacyPolicy(
        cloud_enabled=settings.cloud_enabled,
        require_confirmation=settings.require_cloud_confirmation,
    )
    return build_default_registry(policy=policy)

