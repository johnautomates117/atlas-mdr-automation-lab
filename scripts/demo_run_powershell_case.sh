#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

API_BASE_URL="${ATLAS_API_BASE_URL:-http://localhost:8000}"

echo "Running suspicious PowerShell sample against ${API_BASE_URL}"
RESPONSE="$(curl -fsS -X POST "${API_BASE_URL}/demo/run/suspicious_powershell")"
CASE_ID="$(python3 -c 'import json,sys; print(json.load(sys.stdin)["case_id"])' <<< "${RESPONSE}")"

echo "Case created: ${CASE_ID}"
CASE_JSON="$(curl -fsS "${API_BASE_URL}/cases/${CASE_ID}")"
AUDIT_JSON="$(curl -fsS "${API_BASE_URL}/cases/${CASE_ID}/audit")"

python3 - "${CASE_JSON}" "${AUDIT_JSON}" <<'PY'
import json
import sys

case = json.loads(sys.argv[1])
audit = json.loads(sys.argv[2])

assert case["mitre_techniques"], "MITRE mapping missing"
assert any(query["format"] == "logscale" for query in case["generated_queries"]), "LogScale query missing"
assert case["ai_summary"], "AI summary missing"
assert audit, "Audit log missing"
assert case["cloud_preview"]["redacted_payload"], "Cloud preview redaction missing"

print("Playbook executed")
print("MITRE mapped:", ", ".join(case["mitre_techniques"]))
print("SIEM queries generated:", len(case["generated_queries"]))
print("AI summary created:", case["ai_summary"]["triage_summary"])
print("Audit events written:", len(audit))
PY

python3 -m pytest -q
echo "Tests passed"
