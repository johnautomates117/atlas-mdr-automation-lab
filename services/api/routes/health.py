from __future__ import annotations

from fastapi import APIRouter, Depends

from services.api.config import Settings
from services.api.dependencies import get_settings


router = APIRouter(tags=["health"])


@router.get("/health")
def health(settings: Settings = Depends(get_settings)) -> dict[str, object]:
    return {
        "status": "ok",
        "service": settings.app_name,
        "cloud_enabled": settings.cloud_enabled,
    }

