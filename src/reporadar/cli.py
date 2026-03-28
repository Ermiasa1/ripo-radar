import argparse
import json
from dataclasses import asdict

from reporadar.github import GitHubClient, event_to_json
from reporadar.history import analyze_history, results_as_json
from reporadar.models import RepoEvent
from reporadar.risk import classify_risk


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="reporadar", description="Repo Radar CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    watch = subparsers.add_parser("review", help="Review a repository event from JSON input")
    watch.add_argument("path", help="Path to a JSON file containing a repo event")

    history = subparsers.add_parser("history", help="Analyze a git repository's commit history")
    history.add_argument("repo", help="Path to a git repository")
    history.add_argument("--max-commits", type=int, default=None, help="Limit the number of commits")

    github_pr = subparsers.add_parser("github-pr", help="Fetch a GitHub pull request and score it")
    github_pr.add_argument("owner", help="GitHub organization or user")
    github_pr.add_argument("repo", help="Repository name")
    github_pr.add_argument("number", type=int, help="Pull request number")

    github_commits = subparsers.add_parser(
        "github-commits", help="Fetch recent GitHub commits and score them"
    )
    github_commits.add_argument("owner", help="GitHub organization or user")
    github_commits.add_argument("repo", help="Repository name")
    github_commits.add_argument("--limit", type=int, default=5, help="How many commits to fetch")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "review":
        with open(args.path, "r", encoding="utf-8") as handle:
            payload = json.load(handle)

        event = RepoEvent(**payload)
        result = classify_risk(event)
        print(json.dumps(asdict(result), indent=2))
    elif args.command == "history":
        results = analyze_history(args.repo, args.max_commits)
        print(json.dumps(results_as_json(results), indent=2))
    elif args.command == "github-pr":
        client = GitHubClient()
        event = client.pull_request_to_event(args.owner, args.repo, args.number)
        print(json.dumps(asdict(classify_risk(event)), indent=2))
        print(json.dumps(event_to_json(event), indent=2))
    elif args.command == "github-commits":
        client = GitHubClient()
        events = client.iter_commit_events(args.owner, args.repo, args.limit)
        results = [classify_risk(event) for event in events]
        print(json.dumps([asdict(result) for result in results], indent=2))


if __name__ == "__main__":
    main()
