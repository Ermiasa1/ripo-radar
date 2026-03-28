from __future__ import annotations

import unittest

from reporadar.github import GitHubClient


class FakeGitHubClient(GitHubClient):
    def __init__(self) -> None:
        super().__init__(token="test-token", api_base="https://example.invalid")

    def get_pull_request(self, owner: str, repo: str, number: int):  # type: ignore[override]
        return {"number": number, "title": "docs: update deployment guide", "body": "Only docs changed."}

    def get_pull_request_files(self, owner: str, repo: str, number: int):  # type: ignore[override]
        return [{"filename": "docs/deploy.md"}, {"filename": "docs/usage.rst"}]


class GitHubMappingTests(unittest.TestCase):
    def test_pull_request_to_event_uses_files_and_title(self) -> None:
        client = FakeGitHubClient()
        event = client.pull_request_to_event("pallets", "flask", 42)
        self.assertEqual(event.identifier, "pr#42")
        self.assertEqual(event.repository, "pallets/flask")
        self.assertTrue(event.documentation_only)
        self.assertFalse(event.public_api_touched)

