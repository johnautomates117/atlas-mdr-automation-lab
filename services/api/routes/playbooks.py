from __future__ import annotations

from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException

from services.api.config import Settings
from services.api.dependencies import get_repository, get_settings, get_tool_registry
from services.models.playbooks import Playbook, PlaybookRunResult
from services.orchestrator.playbook_loader import PlaybookLoader
from services.orchestrator.playbook_runner import PlaybookRunner
from services.storage.repositories import AtlasRepository
from services.tools.registry import ToolRegistry


class PlaybookRunRequest(BaseModel):
    alert_id: str


router = APIRouter(prefix="/playbooks", tags=["playbooks"])


@router.get("", response_model=list[Playbook])
def list_playbooks(settings: Settings = Depends(get_settings)) -> list[Playbook]:
    return PlaybookLoader(settings.playbooks_path).load_all()


@router.post("/{playbook_id}/run", response_model=PlaybookRunResult)
def run_playbook(
    playbook_id: str,
    request: PlaybookRunRequest,
    settings: Settings = Depends(get_settings),
    repository: AtlasRepository = Depends(get_repository),
    registry: ToolRegistry = Depends(get_tool_registry),
) -> PlaybookRunResult:
    stored = repository.get_alert(request.alert_id)
    if stored is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    case = repository.get_case(stored.case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    playbook = next(
        (item for item in PlaybookLoader(settings.playbooks_path).load_all() if item.id == playbook_id),
        None,
    )
    if playbook is None:
        raise HTTPException(status_code=404, detail="Playbook not found")
    return PlaybookRunner(repository, registry).run(playbook, stored.alert, case)

