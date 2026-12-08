"""Command-line interface for OpenSource Scout."""
import argparse
import sys

from scout.clients.base import ApiError
from scout.logging_config import configure_logging
from scout.services.issue_service import attach_issues
from scout.services.search_service import find_repositories
from scout.services.summary_service import summarize_repo


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="opensource-scout",
        description="Find active open-source projects and verified beginner issues.",
    )
    parser.add_argument("topic", help="Search topic (e.g., 'machine learning', 'cli')")
    parser.add_argument(
        "-l",
        "--language",
        default=None,
        help="Optional programming language filter (e.g., Python, Rust)",
    )
    parser.add_argument(
        "-n",
        "--limit",
        type=int,
        default=5,
        help="Maximum number of repositories to fetch (default: 5)",
    )
    parser.add_argument(
        "--no-ai",
        action="store_true",
        help="Skip Groq AI summaries and show repository + issue details only",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    configure_logging()
    args = parse_args(argv)

    try:
        repos = find_repositories(args.topic, language=args.language, limit=args.limit)
    except ApiError as exc:
        print(f"API Error: {exc}", file=sys.stderr)
        return 1

    if not repos:
        print("No active repositories found. Try another topic or language.")
        return 0

    for repo in repos:
        try:
            repo = attach_issues(repo, limit=5)
        except ApiError as exc:
            print(f"API Error while fetching issues for {repo.full_name}: {exc}", file=sys.stderr)
            return 1

        print("=" * 72)
        print(f"{repo.full_name} ({repo.language}) | Stars: {repo.stars:,}")
        print(f"URL: {repo.url}")
        if repo.description:
            print(f"Description: {repo.description}")

        if not args.no_ai:
            result = summarize_repo(repo)
            print("\nAI Summary:")
            print(result.summary)

        print(f"\nVerified Beginner Issues ({len(repo.issues)}):")
        if repo.issues:
            for issue in repo.issues:
                print(f"  - [{issue.label}] {issue.title} ({issue.comments} comments)")
                print(f"    {issue.url}")
        else:
            print(f"  None found. Browse: {repo.url}/issues")

    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())