from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException

from services.api.config import Settings
from services.api.dependencies import get_repository, get_settings, get_tool_registry
from services.models.alerts import AlertIngestResponse
from services.orchestrator.workflow_service import ingest_and_run
from services.storage.repositories import AtlasRepository
from services.tools.registry import ToolRegistry


router = APIRouter(prefix="/demo", tags=["demo"])


def _sample_path(settings: Settings, sample_name: str) -> Path:
    safe_name = sample_name.removesuffix(".json")
    return Path(settings.sample_alerts_path) / f"{safe_name}.json"


@router.post("/run/{sample_name}", response_model=AlertIngestResponse)
def run_sample(
    sample_name: str,
    settings: Settings = Depends(get_settings),
    repository: AtlasRepository = Depends(get_repository),
    registry: ToolRegistry = Depends(get_tool_registry),
) -> AlertIngestResponse:
    path = _sample_path(settings, sample_name)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Sample alert not found")
    payload = json.loads(path.read_text(encoding="utf-8"))
    alert, case, selected, _ = ingest_and_run(
        source=str(payload.get("source") or "sample"),
        raw_alert=payload.get("alert") or payload,
        repository=repository,
        registry=registry,
        playbooks_path=settings.playbooks_path,
    )
    return AlertIngestResponse(
        alert_id=alert.alert_id,
        case_id=case.case_id,
        normalised=True,
        selected_playbooks=selected,
    )


@router.post("/load-sample-alerts", response_model=list[AlertIngestResponse])
def load_sample_alerts(
    settings: Settings = Depends(get_settings),
    repository: AtlasRepository = Depends(get_repository),
    registry: ToolRegistry = Depends(get_tool_registry),
) -> list[AlertIngestResponse]:
    responses: list[AlertIngestResponse] = []
    for path in sorted(Path(settings.sample_alerts_path).glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        alert, case, selected, _ = ingest_and_run(
            source=str(payload.get("source") or "sample"),
            raw_alert=payload.get("alert") or payload,
            repository=repository,
            registry=registry,
            playbooks_path=settings.playbooks_path,
        )
        responses.append(
            AlertIngestResponse(
                alert_id=alert.alert_id,
                case_id=case.case_id,
                normalised=True,
                selected_playbooks=selected,
            )
        )
    return responses

