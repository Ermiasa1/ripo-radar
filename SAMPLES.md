# Sample Agent Outputs

These examples show how Repo Radar behaves across a commit history.

## Docs Change

```json
{
  "identifier": "e2cf9fc2f4602e72665df78f2ff0551b399d7089",
  "repository": "demo-history",
  "event_type": "commit",
  "change_summary": "docs: add project overview",
  "risk": "low",
  "architecture_impact": "No material architecture impact detected.",
  "recommended_action": "Log the event and continue monitoring.",
  "approval_needed": false
}
```

## API Change

```json
{
  "identifier": "0aec94a8260ea189c507084af53e91d2556ab89b",
  "repository": "demo-history",
  "event_type": "commit",
  "change_summary": "feat: add public API surface",
  "risk": "medium",
  "architecture_impact": "Downstream consumers may need updates because the public surface changed.",
  "recommended_action": "Continue observation and keep changes under review.",
  "approval_needed": false
}
```

## Security Change

```json
{
  "identifier": "c693dc9e1a68e8f5b66bcf7fe2cf5218b86c7b2c",
  "repository": "demo-history",
  "event_type": "commit",
  "change_summary": "security: add token verification",
  "risk": "high",
  "architecture_impact": "Potential impact to trust boundaries, authentication paths, or safety controls.",
  "recommended_action": "Prepare a review package and wait for approval.",
  "approval_needed": true
}
```
