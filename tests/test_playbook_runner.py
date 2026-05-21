from __future__ import annotations

from services.orchestrator.normaliser import create_case_from_alert, normalise_alert
from services.orchestrator.playbook_loader import PlaybookLoader
from services.orchestrator.playbook_runner import PlaybookRunner
from services.tools.registry import build_default_registry
from tests.conftest import sample_alert


def test_runner_executes_powershell_playbook(repo, playbooks_path: str) -> None:
    payload = sample_alert("suspicious_powershell")
    alert = normalise_alert(payload["source"], payload["alert"])
    case = create_case_from_alert(alert)
    repo.save_alert(alert, case.case_id)
    repo.upsert_case(case)
    playbook = next(
        item
        for item in PlaybookLoader(playbooks_path).load_all()
        if item.id == "suspicious_powershell_triage"
    )

    result = PlaybookRunner(repo, build_default_registry()).run(playbook, alert, case)
    stored = repo.get_case(case.case_id)
    audit = repo.list_audit_events(case.case_id)

    assert result.status == "requires_confirmation"
    assert stored is not None
    assert "T1059.001" in stored.mitre_techniques
    assert stored.generated_queries
    assert stored.ai_summary is not None
    assert stored.cloud_preview is not None
    assert len(audit) == len(playbook.steps)

