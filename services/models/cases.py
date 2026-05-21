from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

from services.models.playbooks import PlaybookStepResult


CaseStatus = Literal["new", "triaged", "needs_review", "closed"]


class Case(BaseModel):
    case_id: str
    alert_id: str
    status: CaseStatus
    severity: str
    title: str
    summary: str | None = None
    mitre_techniques: list[str] = Field(default_factory=list)
    generated_queries: list[dict[str, Any]] = Field(default_factory=list)
    confidence: str | None = None
    ai_summary: dict[str, Any] | None = None
    step_results: list[PlaybookStepResult] = Field(default_factory=list)
    cloud_preview: dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime

