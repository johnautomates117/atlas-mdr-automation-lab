from __future__ import annotations

from pathlib import Path

import yaml

from services.models.playbooks import Playbook


class PlaybookLoader:
    def __init__(self, playbooks_path: str | Path) -> None:
        self.playbooks_path = Path(playbooks_path)

    def load_all(self) -> list[Playbook]:
        if not self.playbooks_path.exists():
            return []
        playbooks: list[Playbook] = []
        for path in sorted(self.playbooks_path.glob("*.yaml")):
            playbooks.append(self.load(path))
        return playbooks

    @staticmethod
    def load(path: str | Path) -> Playbook:
        with Path(path).open("r", encoding="utf-8") as handle:
            data = yaml.safe_load(handle) or {}
        return Playbook.model_validate(data)

