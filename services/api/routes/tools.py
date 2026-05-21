from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from services.api.config import Settings
from services.api.dependencies import get_repository, get_settings, get_tool_registry
from services.models.tools import ToolCallRequest, ToolCallResponse, ToolDefinition
from services.orchestrator.normaliser import normalise_alert
from services.privacy.policies import PrivacyPolicy
from services.privacy.router import PrivacyRouter
from services.storage.repositories import AtlasRepository
from services.tools.base import ToolContext
from services.tools.registry import ToolRegistry


class CloudConfirmRequest(BaseModel):
    payload: dict[str, Any] = Field(default_factory=dict)
    confirmed: bool = False


router = APIRouter(tags=["tools"])


@router.get("/tools", response_model=list[ToolDefinition])
def list_tools(registry: ToolRegistry = Depends(get_tool_registry)) -> list[ToolDefinition]:
    return registry.list_definitions()


@router.post("/tools/call", response_model=ToolCallResponse)
def call_tool(
    request: ToolCallRequest,
    repository: AtlasRepository = Depends(get_repository),
    registry: ToolRegistry = Depends(get_tool_registry),
) -> ToolCallResponse:
    tool = registry.get(request.tool)
    if tool is None:
        raise HTTPException(status_code=404, detail="Tool not found")
    raw_alert = request.input.get("alert") or {}
    alert = normalise_alert(str(raw_alert.get("source") or "manual_tool_call"), raw_alert)
    context = ToolContext(
        case_id=str(request.input.get("case_id") or "C-MANUAL"),
        alert=alert,
        repository=repository,
        previous_outputs=request.input.get("previous_outputs") or {},
    )
    try:
        output = tool.run(request.input, context)
        return ToolCallResponse(tool=request.tool, status="success", output=output)
    except Exception as exc:  # pragma: no cover - API defensive guard
        return ToolCallResponse(tool=request.tool, status="failed", output={}, error=str(exc))


@router.post("/ai/cloud/preview")
def cloud_preview(
    payload: dict[str, Any],
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    router_ = PrivacyRouter(
        PrivacyPolicy(
            cloud_enabled=settings.cloud_enabled,
            require_confirmation=settings.require_cloud_confirmation,
        )
    )
    return router_.cloud_preview(payload)


@router.post("/ai/cloud/confirm")
def cloud_confirm(
    request: CloudConfirmRequest,
    settings: Settings = Depends(get_settings),
) -> dict[str, Any]:
    router_ = PrivacyRouter(
        PrivacyPolicy(
            cloud_enabled=settings.cloud_enabled,
            require_confirmation=settings.require_cloud_confirmation,
        )
    )
    return router_.cloud_confirm(request.payload, confirmed=request.confirmed)

