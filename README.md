# Atlas MDR Automation Lab

[![CI](https://github.com/johnautomates117/atlas-mdr-automation-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/johnautomates117/atlas-mdr-automation-lab/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Local-first](https://img.shields.io/badge/cloud-disabled_by_default-2ea44f)
![Safe simulation](https://img.shields.io/badge/no_live_remediation-safe-blue)

Atlas MDR Automation Lab is a local-first AI-assisted SOAR workflow and security automation platform for portfolio and interview use.

It simulates an MDR workflow with mock EDR and identity alerts:

1. Alert JSON is ingested through FastAPI.
2. The event is normalised into a shared schema.
3. YAML playbooks are matched and executed.
4. Tools extract indicators, map likely MITRE ATT&CK techniques, and generate SIEM queries.
5. A deterministic mock local-LLM triage summary is produced.
6. Optional cloud escalation is previewed with redaction and explicit confirmation requirements.
7. Every decision and tool call is written to a SQLite audit log.

This project does not use real CrowdStrike APIs, real credentials, live remediation, malware detonation, or endpoint isolation.

## Role Alignment

This project is built to demonstrate practical MDR/SOC automation engineering:

- Event-driven REST ingestion through FastAPI.
- SOAR-style YAML playbook selection and ordered step execution.
- Modular Python tool registry for enrichment, MITRE mapping, SIEM queries, AI summaries, redaction, and audit logging.
- PowerShell-to-API demo script for webhook-style alert submission.
- Local-first AI workflow with redacted cloud preview and human approval gates.
- Workflow validation through pytest and GitHub Actions CI.

## Why This Exists

The project demonstrates skills that map directly to SOC/MDR automation work:

- SOAR-style playbooks
- Python and FastAPI automation
- PowerShell helper scripting
- REST API workflows
- JSON and regex parsing
- SIEM query generation
- MITRE ATT&CK mapping
- AI-assisted triage with privacy guardrails
- audit logging and workflow validation
- Docker Compose deployment

## Architecture

```mermaid
flowchart TD
    UI["Streamlit UI"] --> API["FastAPI API"]
    API --> ORCH["Orchestrator"]
    ORCH --> PB["YAML Playbooks"]
    ORCH --> TOOLS["Tool Registry"]
    TOOLS --> MITRE["MITRE Mapper"]
    TOOLS --> SIEM["SIEM Query Generator"]
    TOOLS --> AI["Mock Local AI Summary"]
    TOOLS --> PRIV["Redaction and Cloud Preview"]
    ORCH --> DB["SQLite Cases, Alerts, Audit Events"]
```

## Local Setup

```bash
cd /Users/johngaspar/atlas-mdr-automation-lab
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Run the API:

```bash
./scripts/run_api.sh
```

Run the web UI in a second terminal:

```bash
./scripts/run_web.sh
```

API: `http://localhost:8000`

UI: `http://localhost:8501`

## Demo

With the API running:

```bash
./scripts/demo_run_powershell_case.sh
```

Or post a sample directly:

```bash
curl -X POST http://localhost:8000/demo/run/suspicious_powershell
```

## Demo Screenshots

The Streamlit console shows the case queue, analyst summary, MITRE mappings, generated queries, playbook trace, audit trail, and redacted cloud preview.

![Atlas MDR demo flow](docs/assets/atlas-demo.gif)

![Atlas MDR case triage](docs/assets/atlas-triage.png)

![Atlas MDR cloud preview](docs/assets/atlas-cloud-preview.png)

## Tests

```bash
./scripts/run_tests.sh
```

## Docker

```bash
docker compose up --build
```

Optional local Ollama placeholder:

```bash
docker compose --profile ollama up --build
```

## Security Model

- Cloud calls are disabled by default.
- Cloud preview produces redacted payloads only.
- Hostnames, usernames, IPs, file paths, emails, tokens, API keys, and secrets are redacted.
- The MVP does not run arbitrary shell commands.
- The MVP does not perform real remediation.
- Secrets are configured through environment variables and are not written to audit logs.

## Limitations

- MITRE mapping is rule-based and intentionally small.
- SIEM queries are generated as local examples, including LogScale-style pseudocode.
- AI summary is deterministic mock output for reproducible demos and tests.
- Ollama and cloud clients are stubs for future integration.

## Interview Pitch

I built Atlas MDR Automation Lab to simulate MDR automation end to end: a mock EDR alert arrives, a SOAR-style YAML playbook runs, indicators are extracted, MITRE mappings and SIEM queries are generated, an AI-assisted triage summary is produced locally, optional cloud escalation is redacted and confirmation-gated, and the whole workflow is validated with automated tests.

## Demo Script

Open with the suspicious PowerShell case:

1. Show `POST /alerts/ingest` returning `C-1001` and `suspicious_powershell_triage`.
2. Open the case in Streamlit and show the workflow trace.
3. Show MITRE mappings for `T1059.001`, `T1027`, and `T1059`.
4. Show generic, KQL-style, and LogScale-style investigation queries.
5. Show the cloud preview with host, user, IP, and file data redacted.
6. Close by running `./scripts/run_tests.sh`.
