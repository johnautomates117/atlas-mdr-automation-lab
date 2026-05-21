from __future__ import annotations

from services.orchestrator.normaliser import normalise_alert
from services.tools.base import ToolContext
from services.tools.siem_tools import SiemQueryTool
from tests.conftest import sample_alert


def test_siem_generates_three_query_formats() -> None:
    payload = sample_alert("suspicious_powershell")
    alert = normalise_alert(payload["source"], payload["alert"])
    output = SiemQueryTool().run({}, ToolContext(case_id="C-1", alert=alert))

    assert set(output["formats"]) == {"generic", "kql", "logscale"}
    assert any("-encodedcommand" in query["query"].lower() for query in output["queries"])
    assert any(query["format"] == "logscale" for query in output["queries"])

