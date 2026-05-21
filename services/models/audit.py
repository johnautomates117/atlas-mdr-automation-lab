from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


PrivacyRoute = Literal["LOCAL_ONLY", "CLOUD_PREVIEW", "CLOUD_CONFIRMED"]


class AuditEvent(BaseModel):
    event_id: str
    timestamp: datetime
    case_id: str
    actor: str = "atlas"
    action: str
    tool: str | None = None
    input_hash: str | None = None
    output_hash: str | None = None
    privacy_route: PrivacyRoute = "LOCAL_ONLY"
    status: str
    error: str | None = None
    details: dict[str, Any] = Field(default_factory=dict)

