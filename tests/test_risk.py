from __future__ import annotations

import json
from pathlib import Path
import unittest

from reporadar.models import RepoEvent
from reporadar.risk import classify_risk


FIXTURES = Path(__file__).resolve().parent / "fixtures"


class RiskScoringTests(unittest.TestCase):
    def test_fixture_event_scores_medium(self) -> None:
        payload = json.loads((FIXTURES / "review_event.json").read_text(encoding="utf-8"))
        event = RepoEvent(**payload)
        result = classify_risk(event)
        self.assertEqual(result.risk, "medium")
        self.assertFalse(result.approval_needed)
        self.assertIn("public surface changed", result.architecture_impact)

    def test_security_sensitive_scores_high(self) -> None:
        event = RepoEvent(
            repository="example/project",
            event_type="commit",
            summary="security fix",
            security_sensitive=True,
            code_touched=True,
        )
        result = classify_risk(event)
        self.assertEqual(result.risk, "high")
        self.assertTrue(result.approval_needed)

