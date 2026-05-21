from __future__ import annotations

import re
from typing import Any

from services.models.alerts import Alert
from services.models.playbooks import Playbook, TriggerCondition


def _field_value(alert: Alert, field: str) -> Any:
    if hasattr(alert, field):
        return getattr(alert, field)
    return alert.raw_event.get(field)


def _condition_matches(alert: Alert, condition: TriggerCondition) -> bool:
    value = _field_value(alert, condition.field)
    if condition.exists is not None:
        return (value is not None) is condition.exists
    if condition.equals is not None:
        if isinstance(value, str) and isinstance(condition.equals, str):
            return value.casefold() == condition.equals.casefold()
        return value == condition.equals
    if condition.regex is not None:
        return value is not None and re.search(condition.regex, str(value)) is not None
    return False


def playbook_matches(alert: Alert, playbook: Playbook) -> bool:
    any_conditions = playbook.trigger.any
    all_conditions = playbook.trigger.all
    any_match = True if not any_conditions else any(_condition_matches(alert, item) for item in any_conditions)
    all_match = all(_condition_matches(alert, item) for item in all_conditions)
    return any_match and all_match


def match_playbooks(alert: Alert, playbooks: list[Playbook]) -> list[Playbook]:
    return [playbook for playbook in playbooks if playbook_matches(alert, playbook)]

