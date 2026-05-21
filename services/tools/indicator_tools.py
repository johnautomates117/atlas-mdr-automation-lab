from __future__ import annotations

import re
from typing import Any

from services.tools.base import BaseTool, ToolContext


IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
HASH_RE = re.compile(r"\b[a-fA-F0-9]{32,64}\b")


def _unique(values: list[str | None]) -> list[str]:
    seen: set[str] = set()
    output: list[str] = []
    for value in values:
        if value and value not in seen:
            output.append(value)
            seen.add(value)
    return output


class IndicatorExtractTool(BaseTool):
    name = "indicator.extract"
    description = "Extracts basic indicators from a normalised alert."

    def run(self, input_data: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        alert = context.alert
        searchable = " ".join(str(value) for value in alert.raw_event.values() if value is not None)
        ips = _unique([alert.remote_ip, *IP_RE.findall(searchable)])
        hashes = _unique([alert.file_hash_sha256, *HASH_RE.findall(searchable)])
        indicators = {
            "ips": ips,
            "hashes": hashes,
            "hostnames": _unique([alert.hostname]),
            "users": _unique([alert.username]),
            "processes": _unique([alert.process_name, alert.parent_process]),
            "file_paths": _unique([alert.file_path]),
            "encoded_powershell": bool(
                alert.command_line
                and re.search(r"(?i)(-enc|-encodedcommand|frombase64string)", alert.command_line)
            ),
        }
        return {"indicators": indicators, "source_fields": list(alert.raw_event.keys())}

