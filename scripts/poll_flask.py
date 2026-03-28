from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from reporadar.github import GitHubClient  # noqa: E402
from reporadar.poller import poll_flask_repo  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Poll the Flask repo and persist new events")
    parser.add_argument("--state-file", default="data/flask-state.json", help="Seen-commit state")
    parser.add_argument(
        "--output",
        default="data/flask-events.jsonl",
        help="JSONL file to append new Repo Radar inputs",
    )
    parser.add_argument("--sqlite", default=None, help="Optional SQLite database path")
    parser.add_argument("--limit", type=int, default=5, help="How many recent commits to inspect")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    client = GitHubClient()
    new_events = poll_flask_repo(
        client=client,
        state_file=args.state_file,
        output_file=args.output,
        sqlite_file=args.sqlite,
        limit=args.limit,
    )
    print(f"stored {len(new_events)} new events")


if __name__ == "__main__":
    main()

