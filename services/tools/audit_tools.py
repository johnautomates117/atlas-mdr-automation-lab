from __future__ import annotations

from typing import Any

from services.telemetry.audit_log import write_audit_event
from services.tools.base import BaseTool, ToolContext


class AuditWriteEventTool(BaseTool):
    name = "audit.write_event"
    description = "Writes an audit event to the Atlas audit log."

    def run(self, input_data: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        if context.repository is None:
            return {"written": False, "reason": "No repository was provided."}
        event = write_audit_event(
            context.repository,
            case_id=context.case_id,
            action=str(input_data.get("action") or "manual_audit_event"),
            status=str(input_data.get("status") or "success"),
            tool=input_data.get("tool"),
            input_payload=input_data.get("input_payload"),
            output_payload=input_data.get("output_payload"),
            details=input_data.get("details") or {},
        )
        return {"written": True, "event_id": event.event_id}

