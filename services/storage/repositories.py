from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from services.models.alerts import Alert, StoredAlert
from services.models.audit import AuditEvent
from services.models.cases import Case
from services.storage.db import connect, init_db


def _json_dump(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def _json_load(value: str | None, default: Any) -> Any:
    if value is None:
        return default
    return json.loads(value)


class AtlasRepository:
    def __init__(self, db_path: str | None = None) -> None:
        self.db_path = db_path

    def init(self) -> None:
        init_db(self.db_path)

    def save_alert(self, alert: Alert, case_id: str) -> None:
        created_at = datetime.now(timezone.utc).isoformat()
        with connect(self.db_path) as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO alerts
                    (alert_id, case_id, source, severity, timestamp, data, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    alert.alert_id,
                    case_id,
                    alert.source,
                    alert.severity,
                    alert.timestamp.isoformat(),
                    _json_dump(alert.model_dump(mode="json")),
                    created_at,
                ),
            )
            connection.commit()

    def get_alert(self, alert_id: str) -> StoredAlert | None:
        with connect(self.db_path) as connection:
            row = connection.execute(
                "SELECT case_id, data FROM alerts WHERE alert_id = ?", (alert_id,)
            ).fetchone()
        if row is None:
            return None
        return StoredAlert(alert=Alert.model_validate(_json_load(row["data"], {})), case_id=row["case_id"])

    def upsert_case(self, case: Case) -> None:
        payload = case.model_dump(mode="json")
        with connect(self.db_path) as connection:
            connection.execute(
                """
                INSERT INTO cases (
                    case_id, alert_id, status, severity, title, summary, mitre_techniques,
                    generated_queries, confidence, ai_summary, step_results, cloud_preview,
                    created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(case_id) DO UPDATE SET
                    status=excluded.status,
                    severity=excluded.severity,
                    title=excluded.title,
                    summary=excluded.summary,
                    mitre_techniques=excluded.mitre_techniques,
                    generated_queries=excluded.generated_queries,
                    confidence=excluded.confidence,
                    ai_summary=excluded.ai_summary,
                    step_results=excluded.step_results,
                    cloud_preview=excluded.cloud_preview,
                    updated_at=excluded.updated_at
                """,
                (
                    case.case_id,
                    case.alert_id,
                    case.status,
                    case.severity,
                    case.title,
                    case.summary,
                    _json_dump(payload["mitre_techniques"]),
                    _json_dump(payload["generated_queries"]),
                    case.confidence,
                    _json_dump(payload["ai_summary"]) if payload["ai_summary"] is not None else None,
                    _json_dump(payload["step_results"]),
                    _json_dump(payload["cloud_preview"]) if payload["cloud_preview"] is not None else None,
                    case.created_at.isoformat(),
                    case.updated_at.isoformat(),
                ),
            )
            connection.commit()

    def get_case(self, case_id: str) -> Case | None:
        with connect(self.db_path) as connection:
            row = connection.execute("SELECT * FROM cases WHERE case_id = ?", (case_id,)).fetchone()
        if row is None:
            return None
        return self._row_to_case(row)

    def list_cases(self) -> list[Case]:
        with connect(self.db_path) as connection:
            rows = connection.execute("SELECT * FROM cases ORDER BY created_at DESC").fetchall()
        return [self._row_to_case(row) for row in rows]

    def add_audit_event(self, event: AuditEvent) -> None:
        payload = event.model_dump(mode="json")
        with connect(self.db_path) as connection:
            connection.execute(
                """
                INSERT INTO audit_events (
                    event_id, timestamp, case_id, actor, action, tool, input_hash, output_hash,
                    privacy_route, status, error, details
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.event_id,
                    event.timestamp.isoformat(),
                    event.case_id,
                    event.actor,
                    event.action,
                    event.tool,
                    event.input_hash,
                    event.output_hash,
                    event.privacy_route,
                    event.status,
                    event.error,
                    _json_dump(payload["details"]),
                ),
            )
            connection.commit()

    def list_audit_events(self, case_id: str) -> list[AuditEvent]:
        with connect(self.db_path) as connection:
            rows = connection.execute(
                "SELECT * FROM audit_events WHERE case_id = ? ORDER BY timestamp ASC", (case_id,)
            ).fetchall()
        return [self._row_to_audit_event(row) for row in rows]

    @staticmethod
    def _row_to_case(row: Any) -> Case:
        data = dict(row)
        data["mitre_techniques"] = _json_load(data["mitre_techniques"], [])
        data["generated_queries"] = _json_load(data["generated_queries"], [])
        data["ai_summary"] = _json_load(data["ai_summary"], None)
        data["step_results"] = _json_load(data["step_results"], [])
        data["cloud_preview"] = _json_load(data["cloud_preview"], None)
        return Case.model_validate(data)

    @staticmethod
    def _row_to_audit_event(row: Any) -> AuditEvent:
        data = dict(row)
        data["details"] = _json_load(data["details"], {})
        return AuditEvent.model_validate(data)

