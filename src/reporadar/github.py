from __future__ import annotations

import json
import os
from dataclasses import asdict
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from reporadar.models import RadarResult, RepoEvent
from reporadar.risk import classify_risk
from reporadar.signals import infer_change_signals


class GitHubClient:
    def __init__(self, token: str | None = None, api_base: str = "https://api.github.com") -> None:
        self._token = token or os.getenv("GITHUB_TOKEN")
        self._api_base = api_base.rstrip("/")

    def list_commits(
        self, owner: str, repo: str, per_page: int = 30, page: int = 1
    ) -> list[dict[str, Any]]:
        payload = self._get_json(
            f"/repos/{owner}/{repo}/commits",
            {"per_page": per_page, "page": page},
        )
        return payload if isinstance(payload, list) else []

    def get_commit(self, owner: str, repo: str, sha: str) -> dict[str, Any]:
        payload = self._get_json(f"/repos/{owner}/{repo}/commits/{sha}")
        return payload if isinstance(payload, dict) else {}

    def get_pull_request(self, owner: str, repo: str, number: int) -> dict[str, Any]:
        payload = self._get_json(f"/repos/{owner}/{repo}/pulls/{number}")
        return payload if isinstance(payload, dict) else {}

    def get_pull_request_files(self, owner: str, repo: str, number: int) -> list[dict[str, Any]]:
        payload = self._get_json(f"/repos/{owner}/{repo}/pulls/{number}/files")
        return payload if isinstance(payload, list) else []

    def iter_commit_events(
        self, owner: str, repo: str, limit: int = 5
    ) -> list[RepoEvent]:
        commits = self.list_commits(owner, repo, per_page=min(limit, 100))
        events: list[RepoEvent] = []
        for item in commits[:limit]:
            sha = item.get("sha", "")
            detail = self.get_commit(owner, repo, sha)
            files = [file_info.get("filename", "") for file_info in detail.get("files", [])]
            message = detail.get("commit", {}).get("message", item.get("commit", {}).get("message", ""))
            signals = infer_change_signals(files, message)
            events.append(
                RepoEvent(
                    identifier=sha,
                    repository=f"{owner}/{repo}",
                    event_type="commit",
                    summary=message.splitlines()[0] if message else sha,
                    files_changed=len(files),
                    documentation_only=signals.documentation_only,
                    tests_only=signals.tests_only,
                    code_touched=signals.code_touched,
                    public_api_touched=signals.public_api_touched,
                    security_sensitive=signals.security_sensitive,
                    ci_or_release_touched=signals.ci_or_release_touched,
                    schema_touched=signals.schema_touched,
                )
            )
        return events

    def pull_request_to_event(self, owner: str, repo: str, number: int) -> RepoEvent:
        pr = self.get_pull_request(owner, repo, number)
        files = [file_info.get("filename", "") for file_info in self.get_pull_request_files(owner, repo, number)]
        summary = pr.get("title", f"pull request #{number}")
        body = pr.get("body", "")
        signals = infer_change_signals(files, summary, body)
        return RepoEvent(
            identifier=f"pr#{number}",
            repository=f"{owner}/{repo}",
            event_type="pull_request",
            summary=summary,
            files_changed=len(files),
            documentation_only=signals.documentation_only,
            tests_only=signals.tests_only,
            code_touched=signals.code_touched,
            public_api_touched=signals.public_api_touched,
            security_sensitive=signals.security_sensitive,
            ci_or_release_touched=signals.ci_or_release_touched,
            schema_touched=signals.schema_touched,
        )

    def event_report(self, event: RepoEvent) -> RadarResult:
        return classify_risk(event)

    def _get_json(self, path: str, params: dict[str, Any] | None = None) -> Any:
        query = f"?{urlencode(params)}" if params else ""
        request = Request(
            f"{self._api_base}{path}{query}",
            headers=self._headers(),
        )
        try:
            with urlopen(request, timeout=30) as response:
                charset = response.headers.get_content_charset() or "utf-8"
                return json.loads(response.read().decode(charset))
        except Exception as exc:  # pragma: no cover - network/runtime failure
            raise SystemExit(f"GitHub API request failed for {path}: {exc}") from exc

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "RepoRadar/0.1.0",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers


def event_to_json(event: RepoEvent) -> dict[str, Any]:
    return asdict(event)
