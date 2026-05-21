from __future__ import annotations

import json
from pathlib import Path

import requests


API_BASE_URL = "http://localhost:8000"
ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    for path in sorted((ROOT / "sample_alerts").glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        response = requests.post(f"{API_BASE_URL}/alerts/ingest", json=payload, timeout=20)
        response.raise_for_status()
        print(f"{path.name}: {response.json()}")


if __name__ == "__main__":
    main()

