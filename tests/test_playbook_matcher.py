from __future__ import annotations

from services.orchestrator.normaliser import normalise_alert
from services.orchestrator.playbook_loader import PlaybookLoader
from services.orchestrator.playbook_matcher import match_playbooks
from tests.conftest import sample_alert


def test_matches_suspicious_powershell_playbook(playbooks_path: str) -> None:
    payload = sample_alert("suspicious_powershell")
    alert = normalise_alert(payload["source"], payload["alert"])
    matches = match_playbooks(alert, PlaybookLoader(playbooks_path).load_all())

    assert [match.id for match in matches] == ["suspicious_powershell_triage"]


def test_matches_impossible_travel_playbook(playbooks_path: str) -> None:
    payload = sample_alert("impossible_travel")
    alert = normalise_alert(payload["source"], payload["alert"])
    matches = match_playbooks(alert, PlaybookLoader(playbooks_path).load_all())

    assert [match.id for match in matches] == ["impossible_travel_triage"]

