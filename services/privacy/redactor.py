from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any


EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
WINDOWS_PATH_RE = re.compile(r"[A-Za-z]:\\[^\s\"']+")
HOME_PATH_RE = re.compile(r"/Users/[^\s\"']+|/home/[^\s\"']+")
SECRET_RE = re.compile(
    r"(?i)\b(?:api[_-]?key|token|secret|password)\b\s*[:=]\s*['\"]?([A-Za-z0-9._\-]{8,})"
)

FIELD_LABELS = {
    "hostname": "HOSTNAME",
    "device_name": "HOSTNAME",
    "username": "USER",
    "user": "USER",
    "remote_ip": "IP",
    "ip": "IP",
    "file_path": "FILE_PATH",
    "path": "FILE_PATH",
    "email": "EMAIL",
    "api_key": "SECRET",
    "token": "SECRET",
    "secret": "SECRET",
    "password": "SECRET",
    "serial": "DEVICE_SERIAL",
}


@dataclass
class RedactionState:
    replacements: dict[str, str] = field(default_factory=dict)
    counts: dict[str, int] = field(default_factory=dict)
    redacted_fields: set[str] = field(default_factory=set)

    def placeholder(self, label: str, value: str) -> str:
        if value in self.replacements:
            return self.replacements[value]
        next_id = self.counts.get(label, 0) + 1
        self.counts[label] = next_id
        token = f"[{label}_{next_id}]"
        self.replacements[value] = token
        return token


class Redactor:
    def redact(self, value: Any) -> dict[str, Any]:
        state = RedactionState()
        redacted = self._redact_value(value, state, field_name=None)
        return {
            "redacted": redacted,
            "replacements": state.replacements,
            "redacted_fields": sorted(state.redacted_fields),
        }

    def _redact_value(self, value: Any, state: RedactionState, field_name: str | None) -> Any:
        if isinstance(value, dict):
            return {
                key: self._redact_value(item, state, field_name=str(key).lower())
                for key, item in value.items()
            }
        if isinstance(value, list):
            return [self._redact_value(item, state, field_name=field_name) for item in value]
        if not isinstance(value, str):
            return value

        label = FIELD_LABELS.get(field_name or "")
        if label and value:
            state.redacted_fields.add(field_name or label.lower())
            return state.placeholder(label, value)

        redacted = value
        redacted = self._replace_regex(redacted, EMAIL_RE, "EMAIL", state, field_name)
        redacted = self._replace_regex(redacted, WINDOWS_PATH_RE, "FILE_PATH", state, field_name)
        redacted = self._replace_regex(redacted, HOME_PATH_RE, "FILE_PATH", state, field_name)
        redacted = self._replace_regex(redacted, IP_RE, "IP", state, field_name)

        def replace_secret(match: re.Match[str]) -> str:
            secret = match.group(1)
            state.redacted_fields.add(field_name or "secret")
            return match.group(0).replace(secret, state.placeholder("SECRET", secret))

        return SECRET_RE.sub(replace_secret, redacted)

    @staticmethod
    def _replace_regex(
        value: str,
        pattern: re.Pattern[str],
        label: str,
        state: RedactionState,
        field_name: str | None,
    ) -> str:
        def replace(match: re.Match[str]) -> str:
            state.redacted_fields.add(field_name or label.lower())
            return state.placeholder(label, match.group(0))

        return pattern.sub(replace, value)

