from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from services.api.dependencies import get_repository
from services.models.audit import AuditEvent
from services.models.cases import Case
from services.storage.repositories import AtlasRepository


router = APIRouter(prefix="/cases", tags=["cases"])


@router.get("", response_model=list[Case])
def list_cases(repository: AtlasRepository = Depends(get_repository)) -> list[Case]:
    return repository.list_cases()


@router.get("/{case_id}", response_model=Case)
def get_case(case_id: str, repository: AtlasRepository = Depends(get_repository)) -> Case:
    case = repository.get_case(case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return case


@router.get("/{case_id}/audit", response_model=list[AuditEvent])
def get_case_audit(
    case_id: str, repository: AtlasRepository = Depends(get_repository)
) -> list[AuditEvent]:
    if repository.get_case(case_id) is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return repository.list_audit_events(case_id)

