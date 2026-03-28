from __future__ import annotations

import json
from pathlib import Path
import unittest

from reporadar.signals import infer_change_signals


FIXTURES = Path(__file__).resolve().parent / "fixtures"


class ChangeSignalTests(unittest.TestCase):
    def test_docs_only_is_documentation_only(self) -> None:
        signals = infer_change_signals(["docs/readme.md", "docs/guide.rst"], "docs: update guide")
        self.assertTrue(signals.documentation_only)
        self.assertFalse(signals.tests_only)
        self.assertFalse(signals.code_touched)

    def test_security_and_api_signals(self) -> None:
        signals = infer_change_signals(["src/flask/app.py"], "feat: public api and auth update")
        self.assertTrue(signals.public_api_touched)
        self.assertTrue(signals.security_sensitive)
        self.assertTrue(signals.code_touched)

    def test_fixture_loads(self) -> None:
        payload = json.loads((FIXTURES / "review_event.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["repository"], "example/project")
        self.assertTrue(payload["public_api_touched"])

