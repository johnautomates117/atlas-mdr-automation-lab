# Architecture

Atlas is split into small Python modules:

- `services/api`: FastAPI routes and dependency wiring.
- `services/orchestrator`: normalisation, playbook loading, matching, and execution.
- `services/tools`: typed local tools for indicators, MITRE, SIEM, AI summary, redaction, enrichment, and audit.
- `services/privacy`: redaction and cloud-routing policy.
- `services/storage`: SQLite schema and repositories.
- `apps/web`: Streamlit UI.

```mermaid
sequenceDiagram
    participant User
    participant API
    participant Orchestrator
    participant Tools
    participant SQLite

    User->>API: POST /alerts/ingest
    API->>Orchestrator: normalise and create case
    Orchestrator->>SQLite: store alert and case
    Orchestrator->>SQLite: audit alert_ingested
    Orchestrator->>Orchestrator: match YAML playbooks
    Orchestrator->>Tools: execute playbook steps
    Tools-->>Orchestrator: tool outputs
    Orchestrator->>SQLite: update case and audit each step
    API-->>User: alert_id, case_id, selected_playbooks
```

## Storage

SQLite stores:

- alerts
- cases
- audit events

JSON fields are stored as canonical JSON text to keep the MVP lightweight and portable.

