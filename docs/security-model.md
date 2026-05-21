# Security Model

Atlas is a safe local simulation.

## Defaults

- Cloud is disabled by default with `ATLAS_CLOUD_ENABLED=false`.
- Cloud escalation is preview-only unless explicitly enabled and confirmed.
- The AI summary is deterministic mock output.
- No arbitrary shell execution is exposed.
- No live remediation tools are implemented.
- No real CrowdStrike, Falcon, or LogScale credentials are required.

## Secrets

Secrets should be provided through environment variables only. The audit log records hashes of inputs and outputs rather than full prompts or raw secrets.

## Redaction

Cloud preview redacts:

- hostnames
- usernames
- IP addresses
- file paths
- email addresses
- API keys
- tokens
- passwords and secret-like fields
- device serial fields

## Human Approval

The MVP can suggest containment or escalation, but every remediation decision is marked as requiring human review.

