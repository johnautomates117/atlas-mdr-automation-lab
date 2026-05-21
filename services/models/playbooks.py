from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class TriggerCondition(BaseModel):
    field: str
    equals: Any | None = None
    regex: str | None = None
    exists: bool | None = None


class PlaybookTrigger(BaseModel):
    any: list[TriggerCondition] = Field(default_factory=list)
    all: list[TriggerCondition] = Field(default_factory=list)


class PlaybookStep(BaseModel):
    id: str
    tool: str
    requires_confirmation: bool = False


class Playbook(BaseModel):
    id: str
    name: str
    version: str
    trigger: PlaybookTrigger
    steps: list[PlaybookStep]


class PlaybookStepResult(BaseModel):
    step_id: str
    tool: str
    status: Literal["success", "failed", "skipped", "requires_confirmation"]
    input_summary: str
    output: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None


class PlaybookRunResult(BaseModel):
    playbook_id: str
    case_id: str
    status: Literal["success", "partial_failure", "requires_confirmation"]
    step_results: list[PlaybookStepResult]

