from __future__ import annotations

from services.privacy.redactor import Redactor


def test_redacts_sensitive_fields_and_embedded_values() -> None:
    payload = {
        "hostname": "WIN-LAPTOP-22",
        "username": "alice",
        "remote_ip": "203.0.113.24",
        "file_path": "C:\\Users\\Public\\invoice_viewer.exe",
        "note": "email alice@example.com token=abc123456789",
    }
    result = Redactor().redact(payload)
    redacted = result["redacted"]

    assert redacted["hostname"] == "[HOSTNAME_1]"
    assert redacted["username"] == "[USER_1]"
    assert redacted["remote_ip"] == "[IP_1]"
    assert redacted["file_path"] == "[FILE_PATH_1]"
    assert "alice@example.com" not in redacted["note"]
    assert "abc123456789" not in redacted["note"]

