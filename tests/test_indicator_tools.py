from __future__ import annotations

from services.orchestrator.normaliser import normalise_alert
from services.tools.base import ToolContext
from services.tools.indicator_tools import IndicatorExtractTool
from tests.conftest import sample_alert


def test_indicator_extraction_finds_ip_and_encoded_powershell() -> None:
    payload = sample_alert("suspicious_powershell")
    alert = normalise_alert(payload["source"], payload["alert"])
    output = IndicatorExtractTool().run({}, ToolContext(case_id="C-1", alert=alert))

    assert "203.0.113.24" in output["indicators"]["ips"]
    assert output["indicators"]["encoded_powershell"] is True
    assert "winword.exe" in output["indicators"]["processes"]

