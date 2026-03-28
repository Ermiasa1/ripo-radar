# Repo Radar

Repo Radar is a review-first open-source project for watching repository changes, classifying risk, and summarizing architecture impact before any high-impact action is taken.

## What It Does

- Detects meaningful git and repository events.
- Classifies risk as `low`, `medium`, `high`, or `critical`.
- Summarizes likely architecture impact.
- Requires human approval for high-impact actions.

## Project Status

This repository is a lightweight open-source starter. It includes:

- an operating spec in [`AGENT.md`](./AGENT.md)
- a small Python package with a CLI review command
- an MIT license

## Quick Start

```bash
python -m pip install -e .
reporadar review examples/event.json
```

## Analyze Commit History

You can also scan an entire git history:

```bash
reporadar history demo-history
```

If you want to limit the scan:

```bash
reporadar history demo-history --max-commits 10
```

## Test Suite

Run the local tests with:

```bash
python -m unittest discover -s tests
```

## GitHub Support

Repo Radar can also read real GitHub data at runtime:

```bash
reporadar github-commits pallets flask --limit 3
reporadar github-pr pallets flask 5928
```

If you hit rate limits, set `GITHUB_TOKEN` before running the commands.

If you want a small watcher for Flask specifically, use:

```bash
python scripts/watch_flask.py --limit 5
```

To persist new Flask events to disk or SQLite:

```bash
python scripts/poll_flask.py --output data/flask-events.jsonl
python scripts/poll_flask.py --sqlite data/flask-events.db
```

To score a few Flask commits as a simple harness:

```bash
python scripts/test_flask_history.py
```

## Example Input

```json
{
  "repository": "example/project",
  "event_type": "pull_request",
  "summary": "Public API changed in a dependency update",
  "files_changed": 8,
  "public_api_touched": true,
  "security_sensitive": false,
  "ci_or_release_touched": false,
  "schema_touched": false
}
```

## Output

The CLI returns a JSON result with:

- repository metadata
- change summary
- risk classification
- architecture impact summary
- recommendation
- approval requirement

## Sample Agent Reports

Example outputs from the included demo history:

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

## Repository Layout

- `src/reporadar/cli.py`: command line entry point
- `src/reporadar/models.py`: input and output models
- `src/reporadar/risk.py`: scoring and classification logic
- `src/reporadar/github.py`: GitHub API client and PR/commit ingestion
- `src/reporadar/signals.py`: shared change-signal detection
- `scripts/watch_flask.py`: small watcher that emits Flask repo inputs
- `scripts/test_flask_history.py`: small harness that scores recent Flask commits
- `AGENT.md`: policy and workflow guidance

## Contributing

Contributions are welcome. The safest default is to prefer review and approval over automation when the impact is uncertain.
