from __future__ import annotations

import shutil
import json
import sqlite3
from pathlib import Path
import uuid
import unittest

from reporadar.github import GitHubClient
from reporadar.models import RepoEvent
from reporadar.poller import poll_flask_repo


class FakeClient(GitHubClient):
    def __init__(self, events: list[RepoEvent]) -> None:
        super().__init__(token="test-token", api_base="https://example.invalid")
        self._events = events

    def iter_commit_events(self, owner: str, repo: str, limit: int = 5):  # type: ignore[override]
        return self._events[:limit]


class PollerTests(unittest.TestCase):
    def test_poll_flask_repo_persists_jsonl_and_sqlite(self) -> None:
        events = [
            RepoEvent(
                repository="pallets/flask",
                event_type="commit",
                summary="docs: update guide",
                identifier="sha-1",
                documentation_only=True,
            ),
            RepoEvent(
                repository="pallets/flask",
                event_type="commit",
                summary="security: fix token handling",
                identifier="sha-2",
                security_sensitive=True,
                code_touched=True,
            ),
        ]

        root = Path.cwd() / f".tmp-poller-{uuid.uuid4().hex}"
        root.mkdir(parents=True, exist_ok=False)
        try:
            state_file = root / "state.json"
            output_file = root / "events.jsonl"
            sqlite_file = root / "events.db"

            client = FakeClient(events)
            new_events = poll_flask_repo(
                client=client,
                state_file=str(state_file),
                output_file=str(output_file),
                sqlite_file=str(sqlite_file),
                limit=5,
            )

            self.assertEqual(len(new_events), 2)
            self.assertTrue(state_file.exists())
            self.assertTrue(output_file.exists())
            self.assertTrue(sqlite_file.exists())

            lines = output_file.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 2)
            self.assertEqual(json.loads(lines[0])["identifier"], "sha-1")

            with sqlite3.connect(sqlite_file) as connection:
                rows = connection.execute("SELECT identifier, repository FROM repo_radar_events").fetchall()
            self.assertEqual(rows, [("sha-1", "pallets/flask"), ("sha-2", "pallets/flask")])
        finally:
            shutil.rmtree(root, ignore_errors=True)
