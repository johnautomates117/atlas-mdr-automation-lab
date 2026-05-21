from __future__ import annotations

from services.telemetry.audit_log import hash_payload, write_audit_event


def test_audit_event_is_written(repo) -> None:
    event = write_audit_event(
        repo,
        case_id="C-1",
        action="tool_call",
        tool="mitre.map",
        status="success",
        input_payload={"a": 1},
        output_payload={"b": 2},
    )
    events = repo.list_audit_events("C-1")

    assert events[0].event_id == event.event_id
    assert events[0].input_hash == hash_payload({"a": 1})
    assert events[0].output_hash == hash_payload({"b": 2})

