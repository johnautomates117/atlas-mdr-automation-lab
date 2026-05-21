# Security Policy

Atlas MDR Automation Lab is a local simulation project. It should not be used for live incident response, real endpoint remediation, or real CrowdStrike/Falcon/LogScale API operations.

## Safe Defaults

- No real CrowdStrike credentials are required.
- Cloud escalation is disabled by default.
- Cloud preview redacts sensitive values and marks the route as preview-only.
- Playbooks do not run arbitrary shell commands.
- Remediation is advisory and requires human approval.

## Reporting Security Issues

Open a GitHub issue for project safety bugs that do not contain sensitive data. Do not include real customer data, endpoint telemetry, credentials, API keys, tokens, or incident details.

