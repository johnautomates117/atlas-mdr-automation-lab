from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ToolDefinition(BaseModel):
    name: str
    description: str
    privacy_route: str = "LOCAL_ONLY"


class ToolCallRequest(BaseModel):
    tool: str
    input: dict[str, Any] = Field(default_factory=dict)


class ToolCallResponse(BaseModel):
    tool: str
    status: str
    output: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None

