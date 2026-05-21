from __future__ import annotations

from typing import Any

from services.privacy.policies import PrivacyPolicy
from services.privacy.redactor import Redactor


class PrivacyRouter:
    def __init__(self, policy: PrivacyPolicy | None = None, redactor: Redactor | None = None) -> None:
        self.policy = policy or PrivacyPolicy()
        self.redactor = redactor or Redactor()

    def cloud_preview(self, payload: dict[str, Any]) -> dict[str, Any]:
        redaction = self.redactor.redact(payload)
        return {
            "privacy_route": "CLOUD_PREVIEW",
            "cloud_enabled": self.policy.cloud_enabled,
            "requires_confirmation": self.policy.require_confirmation,
            "allowed_to_send": False,
            "reason": "Cloud calls are disabled or awaiting explicit confirmation.",
            "redacted_payload": redaction["redacted"],
            "redacted_fields": redaction["redacted_fields"],
        }

    def cloud_confirm(self, payload: dict[str, Any], confirmed: bool) -> dict[str, Any]:
        redaction = self.redactor.redact(payload)
        allowed = self.policy.cloud_enabled and confirmed
        route = "CLOUD_CONFIRMED" if allowed else "CLOUD_PREVIEW"
        return {
            "privacy_route": route,
            "cloud_enabled": self.policy.cloud_enabled,
            "requires_confirmation": self.policy.require_confirmation,
            "allowed_to_send": allowed,
            "reason": "Confirmed redacted cloud route." if allowed else "Cloud route not confirmed or disabled.",
            "redacted_payload": redaction["redacted"],
            "redacted_fields": redaction["redacted_fields"],
        }

