from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from pathlib import Path

from reporadar.github import GitHubClient
from reporadar.models import RepoEvent


def poll_flask_repo(
    *,
    client: GitHubClient,
    state_file: str,
    output_file: str | None = None,
    sqlite_file: str | None = None,
    limit: int = 5,
) -> list[RepoEvent]:
    state_path = Path(state_file)
    seen = _load_seen(state_path)

    events = client.iter_commit_events("pallets", "flask", limit=limit)
    new_events = [event for event in events if event.identifier and event.identifier not in seen]

    if output_file:
        _append_jsonl(Path(output_file), new_events)
    if sqlite_file:
        _write_sqlite(Path(sqlite_file), new_events)

    seen.update(event.identifier for event in new_events if event.identifier)
    _save_seen(state_path, seen)
    return new_events


def _load_seen(path: Path) -> set[str]:
    if not path.exists():
        return set()
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return set()
    return set(payload.get("seen", []))


def _save_seen(path: Path, seen: set[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"seen": sorted(seen)}, indent=2), encoding="utf-8")


def _append_jsonl(path: Path, events: list[RepoEvent]) -> None:
    if not events:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        for event in events:
            handle.write(json.dumps(asdict(event), sort_keys=True))
            handle.write("\n")


def _write_sqlite(path: Path, events: list[RepoEvent]) -> None:
    if not events:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS repo_radar_events (
                identifier TEXT PRIMARY KEY,
                repository TEXT NOT NULL,
                event_type TEXT NOT NULL,
                payload TEXT NOT NULL
            )
            """
        )
        for event in events:
            connection.execute(
                """
                INSERT OR REPLACE INTO repo_radar_events (identifier, repository, event_type, payload)
                VALUES (?, ?, ?, ?)
                """,
                (
                    event.identifier,
                    event.repository,
                    event.event_type,
                    json.dumps(asdict(event), sort_keys=True),
                ),
            )
        connection.commit()

