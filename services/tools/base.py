from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from services.models.alerts import Alert
from services.storage.repositories import AtlasRepository


@dataclass
class ToolContext:
    case_id: str
    alert: Alert
    repository: AtlasRepository | None = None
    previous_outputs: dict[str, dict[str, Any]] | None = None


class AtlasTool(Protocol):
    name: str
    description: str
    privacy_route: str

    def run(self, input_data: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        ...


class BaseTool:
    name = "tool.base"
    description = "Base Atlas tool"
    privacy_route = "LOCAL_ONLY"

    def run(self, input_data: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        raise NotImplementedError

