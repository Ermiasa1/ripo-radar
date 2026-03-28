from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from reporadar.github import GitHubClient, event_to_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Watch Flask and emit Repo Radar inputs")
    parser.add_argument("--limit", type=int, default=5, help="How many recent commits to inspect")
    parser.add_argument(
        "--state-file",
        default="flask-watch-state.json",
        help="Track seen commit SHAs across runs",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    client = GitHubClient()
    state_path = Path(args.state_file)
    seen: set[str] = set()
    if state_path.exists():
        seen = set(json.loads(state_path.read_text(encoding="utf-8")).get("seen", []))

    events = client.iter_commit_events("pallets", "flask", args.limit)
    new_events = [event for event in events if event.identifier not in seen]

    for event in new_events:
        print(json.dumps(event_to_json(event), indent=2))
        seen.add(event.identifier)

    state_path.write_text(json.dumps({"seen": sorted(seen)}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
