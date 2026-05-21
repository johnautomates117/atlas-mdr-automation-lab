# Interview Talking Points

## What It Solves

Atlas demonstrates the automation logic MDR teams care about: alert ingestion, parsing, playbook selection, enrichment, SIEM query generation, AI-assisted analyst context, privacy controls, audit logging, and workflow validation.

## MDR/SOAR Mapping

- Alert ingestion: `POST /alerts/ingest`
- SOAR playbooks: YAML files in `playbooks/`
- Tool registry: modular local tools in `services/tools/`
- Case management: SQLite-backed cases and audit history
- Validation: pytest coverage for the workflow

## AI Safety

AI is local-first. The MVP uses deterministic mock output so demos and tests are stable. Cloud escalation is disabled by default, redacted before preview, and confirmation-gated.

## Privacy

The privacy router creates redacted cloud-preview payloads and records the route as `CLOUD_PREVIEW`. Hostnames, usernames, IPs, file paths, and secrets are replaced with placeholders.

## Improvements

Next useful improvements:

- better MITRE rule coverage
- richer LogScale query templates
- real local Ollama summary path
- mock ticketing integration
- workflow editor in the UI
- imported sample telemetry timelines

## 60-Second Pitch

I built Atlas MDR Automation Lab as a local SOAR automation project for MDR workflows. A mock EDR or identity alert comes into FastAPI, gets normalised into a shared schema, and triggers a YAML playbook. The playbook runs local tools for indicator extraction, MITRE ATT&CK mapping, SIEM query generation, a structured AI triage summary, and redacted cloud-escalation preview. Every tool call and decision is written to a SQLite audit log, and pytest validates the workflow end to end. It deliberately avoids real CrowdStrike credentials or live remediation, but it demonstrates the automation patterns used in MDR: event parsing, playbook execution, enrichment, analyst context, privacy controls, and workflow QA.

## 3-Minute Demo Flow

1. Start with the suspicious PowerShell sample and show `POST /alerts/ingest`.
2. Open the Streamlit case view and point to status, confidence, MITRE count, and audit count.
3. Show the playbook trace so the interviewer sees deterministic workflow execution.
4. Open MITRE mappings and explain why encoded PowerShell maps to `T1059.001` and `T1027`.
5. Open Queries and show generic, KQL-style, and LogScale-style outputs.
6. Open Cloud Preview and show redaction plus `allowed_to_send=false`.
7. Run the test suite to demonstrate validation discipline.

## Role Mapping

- SOAR playbooks: YAML playbook engine with ordered tool execution.
- AI workflows: structured mock local AI summary and cloud preview gates.
- Python automation: FastAPI, Pydantic models, SQLite repositories, pytest.
- PowerShell: mock alert sender script for API-triggered workflows.
- SIEM integration: generated generic, KQL-style, and LogScale-style searches.
- QA: unit and integration tests for normalisation, tools, playbooks, redaction, audit, and API ingestion.
