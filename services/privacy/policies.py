from __future__ import annotations

from pydantic import BaseModel


class PrivacyPolicy(BaseModel):
    cloud_enabled: bool = False
    require_confirmation: bool = True

