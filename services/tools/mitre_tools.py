from __future__ import annotations

import re
from typing import Any

from services.tools.base import BaseTool, ToolContext


MITRE_LINKS = {
    "T1059": "https://attack.mitre.org/techniques/T1059/",
    "T1059.001": "https://attack.mitre.org/techniques/T1059/001/",
    "T1027": "https://attack.mitre.org/techniques/T1027/",
    "T1078": "https://attack.mitre.org/techniques/T1078/",
}


def _technique(technique_id: str, name: str, reason: str) -> dict[str, str]:
    return {
        "id": technique_id,
        "name": name,
        "url": MITRE_LINKS[technique_id],
        "reason": reason,
    }


class MitreMapTool(BaseTool):
    name = "mitre.map"
    description = "Maps alert behaviours to likely MITRE ATT&CK techniques."

    def run(self, input_data: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        alert = context.alert
        process = (alert.process_name or "").lower()
        command_line = alert.command_line or ""
        rules_triggered: list[str] = []
        techniques: list[dict[str, str]] = []

        if process == "powershell.exe" and re.search(
            r"(?i)(-enc|-encodedcommand|frombase64string)", command_line
        ):
            rules_triggered.append("encoded_powershell")
            techniques.append(
                _technique(
                    "T1059.001",
                    "PowerShell",
                    "PowerShell process includes encoded or Base64 execution indicators.",
                )
            )
            techniques.append(
                _technique(
                    "T1027",
                    "Obfuscated Files or Information",
                    "Command line includes encoding or obfuscation indicators.",
                )
            )

        if process in {"cmd.exe", "powershell.exe", "wscript.exe", "cscript.exe"}:
            rules_triggered.append("command_or_script_interpreter")
            techniques.append(
                _technique(
                    "T1059",
                    "Command and Scripting Interpreter",
                    f"Process {alert.process_name} is a command or scripting interpreter.",
                )
            )

        impossible_travel = (
            alert.event_type == "login"
            and alert.previous_country
            and alert.current_country
            and alert.previous_country != alert.current_country
            and (alert.time_between_logins_minutes or 9999) <= 60
        )
        anomalous_login = alert.event_type == "login" and alert.mfa_result in {"not_present", "failed"}
        if impossible_travel or anomalous_login:
            rules_triggered.append("anomalous_valid_account_login")
            techniques.append(
                _technique(
                    "T1078",
                    "Valid Accounts",
                    "Login pattern suggests possible abuse of legitimate credentials.",
                )
            )

        deduped: dict[str, dict[str, str]] = {}
        for technique in techniques:
            deduped[technique["id"]] = technique
        return {
            "techniques": list(deduped.values()),
            "technique_ids": list(deduped.keys()),
            "rules_triggered": rules_triggered,
        }

