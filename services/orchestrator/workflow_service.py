from __future__ import annotations

from services.models.alerts import Alert
from services.models.cases import Case
from services.models.playbooks import PlaybookRunResult
from services.orchestrator.normaliser import create_case_from_alert, normalise_alert
from services.orchestrator.playbook_loader import PlaybookLoader
from services.orchestrator.playbook_matcher import match_playbooks
from services.orchestrator.playbook_runner import PlaybookRunner
from services.storage.repositories import AtlasRepository
from services.telemetry.audit_log import write_audit_event
from services.tools.registry import ToolRegistry


def ingest_and_run(
    *,
    source: str,
    raw_alert: dict,
    repository: AtlasRepository,
    registry: ToolRegistry,
    playbooks_path: str,
) -> tuple[Alert, Case, list[str], list[PlaybookRunResult]]:
    alert = normalise_alert(source, raw_alert)
    case = create_case_from_alert(alert)
    repository.save_alert(alert, case.case_id)
    repository.upsert_case(case)
    write_audit_event(
        repository,
        case_id=case.case_id,
        action="alert_ingested",
        status="success",
        input_payload=raw_alert,
        output_payload=alert.model_dump(mode="json"),
        details={"source": source},
    )

    playbooks = PlaybookLoader(playbooks_path).load_all()
    matched = match_playbooks(alert, playbooks)
    if not matched:
        write_audit_event(
            repository,
            case_id=case.case_id,
            action="playbook_matched",
            status="skipped",
            input_payload=alert.model_dump(mode="json"),
            output_payload={"selected_playbooks": []},
            details={"reason": "No playbook trigger matched."},
        )
        return alert, case, [], []

    runner = PlaybookRunner(repository, registry)
    run_results: list[PlaybookRunResult] = []
    for playbook in matched:
        write_audit_event(
            repository,
            case_id=case.case_id,
            action="playbook_matched",
            status="success",
            input_payload=alert.model_dump(mode="json"),
            output_payload={"playbook_id": playbook.id},
            details={"playbook_id": playbook.id},
        )
        run_results.append(runner.run(playbook, alert, case))
        refreshed = repository.get_case(case.case_id)
        if refreshed is not None:
            case = refreshed

    return alert, case, [playbook.id for playbook in matched], run_results

