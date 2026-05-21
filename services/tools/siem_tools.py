from __future__ import annotations

from typing import Any

from services.tools.base import BaseTool, ToolContext


def _quote(value: str) -> str:
    return value.replace('"', '\\"')


class SiemQueryTool(BaseTool):
    name = "siem.generate_queries"
    description = "Generates generic, KQL-style, and LogScale-style investigation queries."

    def run(self, input_data: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        alert = context.alert
        queries: list[dict[str, str]] = []

        if alert.process_name:
            process = _quote(alert.process_name)
            queries.append(
                {
                    "format": "generic",
                    "description": "Find matching process executions.",
                    "query": f'process_name="{process}"',
                }
            )
            queries.append(
                {
                    "format": "kql",
                    "description": "Find matching process executions.",
                    "query": f'DeviceProcessEvents | where FileName =~ "{process}"',
                }
            )
            queries.append(
                {
                    "format": "logscale",
                    "description": "Find matching process executions.",
                    "query": f'process_name="{process}"',
                }
            )

        if alert.command_line and any(token in alert.command_line.lower() for token in ["-enc", "-encodedcommand"]):
            queries.append(
                {
                    "format": "generic",
                    "description": "Find encoded PowerShell style command lines.",
                    "query": 'process_name="powershell.exe" AND command_line CONTAINS "-enc"',
                }
            )
            queries.append(
                {
                    "format": "kql",
                    "description": "Find encoded PowerShell style command lines.",
                    "query": 'DeviceProcessEvents | where FileName =~ "powershell.exe" '
                    '| where ProcessCommandLine has_any ("-enc", "-encodedcommand")',
                }
            )
            queries.append(
                {
                    "format": "logscale",
                    "description": "Find encoded PowerShell style command lines.",
                    "query": 'process_name="powershell.exe" command_line=/-enc|-encodedcommand/i',
                }
            )

        if alert.remote_ip:
            ip = _quote(alert.remote_ip)
            queries.append(
                {
                    "format": "generic",
                    "description": "Search the remote IP across events.",
                    "query": f'remote_ip="{ip}"',
                }
            )
            queries.append(
                {
                    "format": "kql",
                    "description": "Search the remote IP across events.",
                    "query": f'DeviceNetworkEvents | where RemoteIP == "{ip}"',
                }
            )
            queries.append(
                {
                    "format": "logscale",
                    "description": "Search the remote IP across events.",
                    "query": f'remote_ip="{ip}"',
                }
            )

        if alert.username:
            user = _quote(alert.username)
            queries.append(
                {
                    "format": "generic",
                    "description": "Review user activity around the alert time.",
                    "query": f'username="{user}" AND timestamp BETWEEN alert_time-24h AND alert_time+1h',
                }
            )
            queries.append(
                {
                    "format": "kql",
                    "description": "Review user activity around the alert time.",
                    "query": f'DeviceEvents | where AccountName =~ "{user}"',
                }
            )
            queries.append(
                {
                    "format": "logscale",
                    "description": "Review user activity around the alert time.",
                    "query": f'username="{user}"',
                }
            )

        if alert.hostname:
            host = _quote(alert.hostname)
            queries.append(
                {
                    "format": "generic",
                    "description": "Search host activity around the alert.",
                    "query": f'hostname="{host}"',
                }
            )
            queries.append(
                {
                    "format": "kql",
                    "description": "Search host activity around the alert.",
                    "query": f'DeviceEvents | where DeviceName =~ "{host}"',
                }
            )
            queries.append(
                {
                    "format": "logscale",
                    "description": "Search host activity around the alert.",
                    "query": f'hostname="{host}"',
                }
            )

        if alert.file_hash_sha256:
            file_hash = _quote(alert.file_hash_sha256)
            queries.append(
                {
                    "format": "generic",
                    "description": "Search file hash across endpoint telemetry.",
                    "query": f'file_hash_sha256="{file_hash}"',
                }
            )
            queries.append(
                {
                    "format": "kql",
                    "description": "Search file hash across endpoint telemetry.",
                    "query": f'DeviceFileEvents | where SHA256 == "{file_hash}"',
                }
            )
            queries.append(
                {
                    "format": "logscale",
                    "description": "Search file hash across endpoint telemetry.",
                    "query": f'file_hash_sha256="{file_hash}"',
                }
            )

        return {"queries": queries, "formats": sorted({query["format"] for query in queries})}

