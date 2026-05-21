from __future__ import annotations

import re
import uuid
from datetime import datetime, timezone
from typing import Any

from services.models.alerts import Alert
from services.models.cases import Case


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _parse_timestamp(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if isinstance(value, str) and value.strip():
        candidate = value.replace("Z", "+00:00")
        try:
            parsed = datetime.fromisoformat(candidate)
            return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
        except ValueError:
            return _now()
    return _now()


def _optional_str(raw: dict[str, Any], key: str) -> str | None:
    value = raw.get(key)
    if value is None:
        return None
    return str(value)


def _optional_int(raw: dict[str, Any], key: str) -> int | None:
    value = raw.get(key)
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def derive_case_id(alert_id: str) -> str:
    suffix = re.sub(r"[^A-Za-z0-9_-]", "-", alert_id)
    if suffix.startswith("A-"):
        suffix = suffix[2:]
    return f"C-{suffix}"


def normalise_alert(source: str, raw_event: dict[str, Any]) -> Alert:
    alert_id = str(raw_event.get("alert_id") or f"A-{uuid.uuid4().hex[:8].upper()}")
    return Alert(
        alert_id=alert_id,
        source=source,
        severity=str(raw_event.get("severity") or "unknown").lower(),
        timestamp=_parse_timestamp(raw_event.get("timestamp")),
        hostname=_optional_str(raw_event, "hostname"),
        username=_optional_str(raw_event, "username"),
        process_name=_optional_str(raw_event, "process_name"),
        command_line=_optional_str(raw_event, "command_line"),
        parent_process=_optional_str(raw_event, "parent_process"),
        remote_ip=_optional_str(raw_event, "remote_ip"),
        file_hash_sha256=_optional_str(raw_event, "file_hash_sha256"),
        file_path=_optional_str(raw_event, "file_path"),
        event_type=_optional_str(raw_event, "event_type"),
        previous_country=_optional_str(raw_event, "previous_country"),
        current_country=_optional_str(raw_event, "current_country"),
        time_between_logins_minutes=_optional_int(raw_event, "time_between_logins_minutes"),
        mfa_result=_optional_str(raw_event, "mfa_result"),
        raw_event=raw_event,
    )


def case_title_for_alert(alert: Alert) -> str:
    process = (alert.process_name or "").lower()
    if process == "powershell.exe":
        return f"Suspicious PowerShell alert on {alert.hostname or 'unknown host'}"
    if alert.event_type == "login" and alert.current_country and alert.previous_country:
        return f"Impossible travel login for {alert.username or 'unknown user'}"
    if alert.file_hash_sha256:
        file_name = alert.raw_event.get("file_name") or alert.process_name or "file"
        return f"Malware hash alert for {file_name}"
    return f"Atlas case for alert {alert.alert_id}"


def create_case_from_alert(alert: Alert) -> Case:
    created_at = _now()
    return Case(
        case_id=derive_case_id(alert.alert_id),
        alert_id=alert.alert_id,
        status="new",
        severity=alert.severity,
        title=case_title_for_alert(alert),
        created_at=created_at,
        updated_at=created_at,
    )
