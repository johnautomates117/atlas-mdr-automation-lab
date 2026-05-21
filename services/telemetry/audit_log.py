from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from typing import Any

from services.models.audit import AuditEvent, PrivacyRoute
from services.storage.repositories import AtlasRepository


def hash_payload(payload: Any) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def write_audit_event(
    repository: AtlasRepository,
    *,
    case_id: str,
    action: str,
    status: str,
    actor: str = "atlas",
    tool: str | None = None,
    input_payload: Any | None = None,
    output_payload: Any | None = None,
    privacy_route: PrivacyRoute = "LOCAL_ONLY",
    error: str | None = None,
    details: dict[str, Any] | None = None,
) -> AuditEvent:
    event = AuditEvent(
        event_id=f"E-{uuid.uuid4().hex[:12].upper()}",
        timestamp=datetime.now(timezone.utc),
        case_id=case_id,
        actor=actor,
        action=action,
        tool=tool,
        input_hash=hash_payload(input_payload) if input_payload is not None else None,
        output_hash=hash_payload(output_payload) if output_payload is not None else None,
        privacy_route=privacy_route,
        status=status,
        error=error,
        details=details or {},
    )
    repository.add_audit_event(event)
    return event

