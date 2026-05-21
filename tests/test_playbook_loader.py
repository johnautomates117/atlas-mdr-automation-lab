from __future__ import annotations

from services.orchestrator.playbook_loader import PlaybookLoader


def test_loads_all_sample_playbooks(playbooks_path: str) -> None:
    playbooks = PlaybookLoader(playbooks_path).load_all()
    ids = {playbook.id for playbook in playbooks}

    assert "suspicious_powershell_triage" in ids
    assert "impossible_travel_triage" in ids
    assert "malware_hash_triage" in ids

