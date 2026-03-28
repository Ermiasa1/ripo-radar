from __future__ import annotations

import subprocess
from dataclasses import asdict
from pathlib import Path

from reporadar.models import RadarResult, RepoEvent
from reporadar.signals import infer_change_signals
from reporadar.risk import classify_risk


def analyze_history(repo_path: str, max_commits: int | None = None) -> list[RadarResult]:
    repo = Path(repo_path)
    commits = _list_commits(repo, max_commits)
    results: list[RadarResult] = []

    for commit in commits:
        files = _changed_files(repo, commit)
        message = _commit_message(repo, commit)
        signals = infer_change_signals(files, message)
        event = RepoEvent(
            identifier=commit,
            repository=str(repo),
            event_type="commit",
            summary=message,
            files_changed=len(files),
            documentation_only=signals.documentation_only,
            tests_only=signals.tests_only,
            code_touched=signals.code_touched,
            public_api_touched=signals.public_api_touched,
            security_sensitive=signals.security_sensitive,
            ci_or_release_touched=signals.ci_or_release_touched,
            schema_touched=signals.schema_touched,
        )
        result = classify_risk(event)
        results.append(result)

    return results


def results_as_json(results: list[RadarResult]) -> list[dict[str, object]]:
    return [asdict(result) for result in results]


def _run_git(repo: Path, *args: str) -> str:
    try:
        completed = subprocess.run(
            ["git", "-C", str(repo), *args],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as exc:
        message = exc.stderr.strip() or exc.stdout.strip() or "git command failed"
        raise SystemExit(f"Repo Radar could not read git history for {repo}: {message}") from exc
    return completed.stdout


def _list_commits(repo: Path, max_commits: int | None) -> list[str]:
    args = ["rev-list", "--reverse", "HEAD"]
    if max_commits is not None:
        args.extend(["--max-count", str(max_commits)])
    output = _run_git(repo, *args)
    return [line for line in output.splitlines() if line.strip()]


def _changed_files(repo: Path, commit: str) -> list[str]:
    output = _run_git(repo, "diff-tree", "--root", "--no-commit-id", "--name-only", "-r", commit)
    return [line for line in output.splitlines() if line.strip()]


def _commit_message(repo: Path, commit: str) -> str:
    return _run_git(repo, "show", "-s", "--format=%s", commit).strip()
