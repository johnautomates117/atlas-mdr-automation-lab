from __future__ import annotations

from typing import Any

from services.tools.base import BaseTool, ToolContext


class HashEnrichMockTool(BaseTool):
    name = "hash.enrich_mock"
    description = "Mock hash enrichment for local demos."

    def run(self, input_data: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        file_hash = context.alert.file_hash_sha256
        if not file_hash:
            return {"verdict": "not_applicable", "reason": "No file hash present."}
        suspicious = file_hash.lower().startswith(("d2", "bad", "deadbeef"))
        return {
            "hash": file_hash,
            "verdict": "suspicious" if suspicious else "unknown",
            "source": "mock_local_enrichment",
            "confidence": "medium" if suspicious else "low",
        }

