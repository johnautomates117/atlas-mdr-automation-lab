from __future__ import annotations

from typing import Any

from services.privacy.policies import PrivacyPolicy
from services.privacy.router import PrivacyRouter
from services.tools.base import BaseTool, ToolContext


def _previous(context: ToolContext, key: str) -> dict[str, Any]:
    previous = context.previous_outputs or {}
    return previous.get(key, {})


class LocalTriageSummaryTool(BaseTool):
    name = "ai.local_triage_summary"
    description = "Creates a deterministic mock local-LLM triage summary."

    def run(self, input_data: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        alert = context.alert
        mitre = _previous(context, "mitre.map")
        siem = _previous(context, "siem.generate_queries")
        technique_ids = mitre.get("technique_ids", [])
        query_strings = [query["query"] for query in siem.get("queries", [])[:6]]

        if "T1059.001" in technique_ids:
            summary = "Suspicious encoded PowerShell execution launched from a parent process."
            why = "Encoded PowerShell is a common execution and defence-evasion pattern."
            next_steps = [
                "Decode the PowerShell payload only in a safe analysis environment.",
                "Review parent and child process activity.",
                "Search the command line and remote IP across endpoint telemetry.",
                "Check whether the user opened a suspicious document before execution.",
                "Escalate if lateral movement or credential access indicators appear.",
            ]
            confidence = "high"
        elif "T1078" in technique_ids:
            summary = "Anomalous login pattern suggests possible valid account abuse."
            why = "Fast country changes and missing MFA can indicate compromised credentials."
            next_steps = [
                "Confirm whether travel is expected for the user.",
                "Review MFA status, source IP history, and recent failed logins.",
                "Search for additional activity by the same user after the login.",
                "Escalate account containment decisions for human approval.",
            ]
            confidence = "high"
        elif alert.file_hash_sha256:
            summary = "Executable hash alert requires enrichment and host activity review."
            why = "Unknown or suspicious executables can indicate malware staging or execution."
            next_steps = [
                "Check hash reputation in mock enrichment results.",
                "Search the file hash across hosts.",
                "Review process ancestry and file creation events.",
                "Require human approval before containment or remediation.",
            ]
            confidence = "medium"
        else:
            summary = "Alert requires analyst review because no high-confidence rule matched."
            why = "The available fields are insufficient for a confident automated assessment."
            next_steps = ["Collect more endpoint, identity, and network context."]
            confidence = "low"

        missing_context = [
            "No real EDR timeline was queried.",
            "No real CrowdStrike or LogScale API call was made.",
            "No malware detonation or live remediation was performed.",
        ]
        return {
            "triage_summary": summary,
            "why_it_matters": why,
            "likely_mitre": technique_ids,
            "recommended_next_steps": next_steps,
            "suggested_queries": query_strings,
            "confidence": confidence,
            "missing_context": missing_context,
            "human_review_required": True,
            "source_alert_fields_used": list(alert.raw_event.keys()),
            "rules_triggered": mitre.get("rules_triggered", []),
        }


class CloudPreviewTool(BaseTool):
    name = "ai.cloud_preview"
    description = "Builds a redacted cloud escalation preview without sending data."
    privacy_route = "CLOUD_PREVIEW"

    def __init__(self, policy: PrivacyPolicy | None = None) -> None:
        self.router = PrivacyRouter(policy=policy or PrivacyPolicy())

    def run(self, input_data: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        payload = {
            "alert": context.alert.model_dump(mode="json"),
            "ai_summary": _previous(context, "ai.local_triage_summary"),
            "mitre": _previous(context, "mitre.map"),
            "queries": _previous(context, "siem.generate_queries"),
        }
        return self.router.cloud_preview(payload)

