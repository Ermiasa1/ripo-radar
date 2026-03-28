from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from reporadar.github import GitHubClient
from reporadar.risk import classify_risk


def main() -> None:
    client = GitHubClient()
    events = client.iter_commit_events("pallets", "flask", limit=3)
    results = [classify_risk(event) for event in events]

    for result in results:
        print(json.dumps(result.__dict__, indent=2))


if __name__ == "__main__":
    main()
