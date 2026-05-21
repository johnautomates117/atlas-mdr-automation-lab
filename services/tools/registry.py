from __future__ import annotations

from services.models.tools import ToolDefinition
from services.privacy.policies import PrivacyPolicy
from services.tools.ai_tools import CloudPreviewTool, LocalTriageSummaryTool
from services.tools.audit_tools import AuditWriteEventTool
from services.tools.base import AtlasTool
from services.tools.enrichment_mock_tools import HashEnrichMockTool
from services.tools.indicator_tools import IndicatorExtractTool
from services.tools.mitre_tools import MitreMapTool
from services.tools.redaction_tools import RedactEventTool
from services.tools.siem_tools import SiemQueryTool


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, AtlasTool] = {}

    def register(self, tool: AtlasTool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> AtlasTool | None:
        return self._tools.get(name)

    def list_definitions(self) -> list[ToolDefinition]:
        return [
            ToolDefinition(
                name=tool.name,
                description=tool.description,
                privacy_route=getattr(tool, "privacy_route", "LOCAL_ONLY"),
            )
            for tool in sorted(self._tools.values(), key=lambda item: item.name)
        ]


def build_default_registry(policy: PrivacyPolicy | None = None) -> ToolRegistry:
    registry = ToolRegistry()
    for tool in [
        IndicatorExtractTool(),
        MitreMapTool(),
        SiemQueryTool(),
        LocalTriageSummaryTool(),
        RedactEventTool(),
        CloudPreviewTool(policy=policy),
        AuditWriteEventTool(),
        HashEnrichMockTool(),
    ]:
        registry.register(tool)
    return registry

