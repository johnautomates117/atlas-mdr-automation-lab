from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class Alert(BaseModel):
    alert_id: str
    source: str
    severity: str = "unknown"
    timestamp: datetime
    hostname: str | None = None
    username: str | None = None
    process_name: str | None = None
    command_line: str | None = None
    parent_process: str | None = None
    remote_ip: str | None = None
    file_hash_sha256: str | None = None
    file_path: str | None = None
    event_type: str | None = None
    previous_country: str | None = None
    current_country: str | None = None
    time_between_logins_minutes: int | None = None
    mfa_result: str | None = None
    raw_event: dict[str, Any] = Field(default_factory=dict)


class AlertIngestRequest(BaseModel):
    source: str
    alert: dict[str, Any]


class AlertIngestResponse(BaseModel):
    alert_id: str
    case_id: str
    normalised: bool
    selected_playbooks: list[str]


class StoredAlert(BaseModel):
    alert: Alert
    case_id: str

