from __future__ import annotations

from services.orchestrator.normaliser import normalise_alert
from services.tools.base import ToolContext
from services.tools.mitre_tools import MitreMapTool
from tests.conftest import sample_alert


def test_mitre_maps_encoded_powershell() -> None:
    payload = sample_alert("suspicious_powershell")
    alert = normalise_alert(payload["source"], payload["alert"])
    output = MitreMapTool().run({}, ToolContext(case_id="C-1", alert=alert))

    assert "T1059.001" in output["technique_ids"]
    assert "T1027" in output["technique_ids"]
    assert "T1059" in output["technique_ids"]


def test_mitre_maps_impossible_travel_to_valid_accounts() -> None:
    payload = sample_alert("impossible_travel")
    alert = normalise_alert(payload["source"], payload["alert"])
    output = MitreMapTool().run({}, ToolContext(case_id="C-1", alert=alert))

    assert output["technique_ids"] == ["T1078"]

