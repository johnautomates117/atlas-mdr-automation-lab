# Roadmap

## Phase 0: Scaffold

- repository structure
- FastAPI skeleton
- Streamlit skeleton
- tests skeleton
- README

## Phase 1: Alert Ingestion

- ingest mock alerts
- normalise events
- create cases
- store alerts and cases in SQLite

## Phase 2: Playbook Engine

- load YAML playbooks
- match triggers
- execute ordered tool steps
- write audit events

## Phase 3: Security Tools

- indicator extraction
- MITRE mapping
- SIEM query generation
- mock enrichment

## Phase 4: AI Triage

- deterministic mock AI summary
- Ollama adapter stub
- structured output schema

## Phase 5: Privacy Router

- redaction
- cloud preview
- confirmation gate

## Phase 6: Web UI

- case list
- case detail
- playbook trace
- query output
- audit log

## Phase 7: Validation

- pytest coverage
- malformed alert handling
- playbook regression tests
- redaction tests

