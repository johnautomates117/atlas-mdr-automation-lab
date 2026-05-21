from __future__ import annotations

from services.orchestrator.normaliser import create_case_from_alert, normalise_alert
from tests.conftest import sample_alert


def test_normalises_suspicious_powershell_alert() -> None:
    payload = sample_alert("suspicious_powershell")
    alert = normalise_alert(payload["source"], payload["alert"])

    assert alert.alert_id == "A-1001"
    assert alert.source == "mock_edr"
    assert alert.severity == "medium"
    assert alert.process_name == "powershell.exe"
    assert alert.command_line and "-enc" in alert.command_line


def test_malformed_alert_gets_safe_defaults() -> None:
    payload = sample_alert("malformed_alert")
    alert = normalise_alert(payload["source"], payload["alert"])
    case = create_case_from_alert(alert)

    assert alert.alert_id.startswith("A-")
    assert alert.severity == "unknown"
    assert alert.command_line == "12345"
    assert case.case_id.startswith("C-")

