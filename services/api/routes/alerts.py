from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from services.api.config import Settings
from services.api.dependencies import get_repository, get_settings, get_tool_registry
from services.models.alerts import AlertIngestRequest, AlertIngestResponse, StoredAlert
from services.orchestrator.workflow_service import ingest_and_run
from services.storage.repositories import AtlasRepository
from services.tools.registry import ToolRegistry


router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.post("/ingest", response_model=AlertIngestResponse)
def ingest_alert(
    request: AlertIngestRequest,
    settings: Settings = Depends(get_settings),
    repository: AtlasRepository = Depends(get_repository),
    registry: ToolRegistry = Depends(get_tool_registry),
) -> AlertIngestResponse:
    alert, case, selected, _ = ingest_and_run(
        source=request.source,
        raw_alert=request.alert,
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


@router.get("/{alert_id}", response_model=StoredAlert)
def get_alert(
    alert_id: str,
    repository: AtlasRepository = Depends(get_repository),
) -> StoredAlert:
    stored = repository.get_alert(alert_id)
    if stored is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return stored

