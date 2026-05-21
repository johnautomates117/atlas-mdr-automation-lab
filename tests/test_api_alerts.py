from __future__ import annotations

from fastapi.testclient import TestClient

from services.api.main import app
from tests.conftest import ROOT, sample_alert


def test_api_ingests_alert_and_creates_case(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("ATLAS_DB_PATH", str(tmp_path / "api.db"))
    monkeypatch.setenv("ATLAS_PLAYBOOKS_PATH", str(ROOT / "playbooks"))
    client = TestClient(app)

    response = client.post("/alerts/ingest", json=sample_alert("suspicious_powershell"))

    assert response.status_code == 200
    body = response.json()
    assert body["case_id"] == "C-1001"
    assert body["selected_playbooks"] == ["suspicious_powershell_triage"]

    case = client.get(f"/cases/{body['case_id']}").json()
    audit = client.get(f"/cases/{body['case_id']}/audit").json()

    assert "T1059.001" in case["mitre_techniques"]
    assert any(query["format"] == "logscale" for query in case["generated_queries"])
    assert case["ai_summary"]["human_review_required"] is True
    assert case["cloud_preview"]["allowed_to_send"] is False
    assert len(audit) >= 7

