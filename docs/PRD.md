# Product Requirements: Atlas MDR Automation Lab

## Summary

Atlas MDR Automation Lab is a local-first AI-assisted SOAR workflow and security automation lab. It uses mock alerts and local integrations to demonstrate MDR triage automation without real CrowdStrike access or real remediation.

## MVP

Atlas MDR v0.1 supports:

- `POST /alerts/ingest`
- alert normalisation
- SQLite-backed cases and audit events
- YAML playbook matching and execution
- indicator extraction
- rule-based MITRE ATT&CK mapping
- generic, KQL-style, and LogScale-style SIEM query generation
- deterministic mock AI triage summaries
- redacted cloud escalation preview
- pytest validation

## Non-goals

- real CrowdStrike API integration
- real Falcon or LogScale credentials
- malware detonation
- endpoint isolation
- autonomous remediation
- always-on voice assistant
- robot control

## Acceptance Criteria

- Suspicious PowerShell sample creates a case.
- The suspicious PowerShell playbook runs.
- MITRE mappings include `T1059.001` and `T1027`.
- SIEM queries are generated in all three formats.
- AI triage summary is present.
- Cloud preview redacts sensitive values.
- Audit log includes ingestion, playbook matching, and tool calls.
- Tests pass locally.

