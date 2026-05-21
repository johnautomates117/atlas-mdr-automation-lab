# Playbook Design

Playbooks are YAML files with:

- metadata: `id`, `name`, `version`
- trigger conditions under `any` and `all`
- ordered tool steps
- optional `requires_confirmation`

Example:

```yaml
id: suspicious_powershell_triage
trigger:
  any:
    - field: process_name
      equals: powershell.exe
steps:
  - id: extract_indicators
    tool: indicator.extract
  - id: map_mitre
    tool: mitre.map
```

## Trigger Matching

- `equals` is case-insensitive for strings.
- `regex` runs against stringified field values.
- `exists` checks whether a field is present after normalisation.

## Tool Execution

Tools execute in order. Failures are captured in step results and audit events so one broken tool does not crash the whole workflow.

