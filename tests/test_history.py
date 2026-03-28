from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
import uuid
import unittest

from reporadar.history import analyze_history


class HistoryAnalysisTests(unittest.TestCase):
    def test_analyze_history_reads_commits(self) -> None:
        repo = Path.cwd() / f".tmp-history-{uuid.uuid4().hex}"
        repo.mkdir(parents=True, exist_ok=False)
        try:
            self._git(repo, "init")
            self._git(repo, "config", "user.name", "Repo Radar")
            self._git(repo, "config", "user.email", "demo@example.com")

            (repo / "README.md").write_text("# demo\n", encoding="utf-8")
            self._git(repo, "add", "README.md")
            self._git(repo, "commit", "-m", "docs: add readme")

            (repo / "src").mkdir()
            (repo / "src" / "auth.py").write_text("def verify(token):\n    return token\n", encoding="utf-8")
            self._git(repo, "add", "src/auth.py")
            self._git(repo, "commit", "-m", "security: add token verification")

            results = analyze_history(str(repo), max_commits=2)
            self.assertEqual(len(results), 2)
            self.assertEqual(results[0].risk, "low")
            self.assertEqual(results[1].risk, "high")
            self.assertTrue(results[1].approval_needed)
        finally:
            shutil.rmtree(repo, ignore_errors=True)

    def _git(self, repo: Path, *args: str) -> None:
        subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True)
