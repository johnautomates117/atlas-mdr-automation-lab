from __future__ import annotations

import json
from pathlib import Path

import pytest

from services.storage.repositories import AtlasRepository


ROOT = Path(__file__).resolve().parents[1]


def sample_alert(name: str) -> dict:
    return json.loads((ROOT / "sample_alerts" / f"{name}.json").read_text(encoding="utf-8"))


@pytest.fixture
def repo(tmp_path: Path) -> AtlasRepository:
    repository = AtlasRepository(str(tmp_path / "atlas.db"))
    repository.init()
    return repository


@pytest.fixture
def playbooks_path() -> str:
    return str(ROOT / "playbooks")

