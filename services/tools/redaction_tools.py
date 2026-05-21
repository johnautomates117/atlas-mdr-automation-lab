from __future__ import annotations

from typing import Any

from services.privacy.redactor import Redactor
from services.tools.base import BaseTool, ToolContext


class RedactEventTool(BaseTool):
    name = "redaction.redact_event"
    description = "Redacts sensitive alert and case fields before cloud preview."

    def __init__(self, redactor: Redactor | None = None) -> None:
        self.redactor = redactor or Redactor()

    def run(self, input_data: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        payload = input_data.get("payload") or input_data.get("alert") or context.alert.model_dump(mode="json")
        return self.redactor.redact(payload)

