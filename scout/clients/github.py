"""GitHub API: repository search + verified beginner issue fetch."""
import logging
from datetime import datetime, timedelta, timezone

from scout.clients.base import get_client
from scout.config import GITHUB_API
from scout.models.repository import Issue, Repository

log = logging.getLogger(__name__)

BEGINNER_LABELS = ("good first issue", "help wanted", "first-timers-only")


def _clamp_limit(limit: int) -> int:
    return max(1, min(limit, 100))


def _active_since_date(days: int = 365) -> str:
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    return cutoff.strftime("%Y-%m-%d")


def search_repositories(
    topic: str,
    language: str | None = None,
    limit: int = 5,
    active_days: int = 365,
) -> list[Repository]:
    """Search active, non-archived repos. Propagates ApiError on API failures."""
    if not topic or not topic.strip():
        return []

    per_page = _clamp_limit(limit)
    q = f"{topic.strip()} archived:false pushed:>{_active_since_date(active_days)}"
    if language and language.strip():
        q += f" language:{language.strip()}"

    data = get_client().get(
        f"{GITHUB_API}/search/repositories",
        params={"q": q, "sort": "stars", "order": "desc", "per_page": per_page},
    )
    if not data or "items" not in data:
        return []

    repos: list[Repository] = []
    for item in data["items"]:
        full_name = item.get("full_name")
        html_url = item.get("html_url")
        if not full_name or not html_url:
            continue
        repos.append(
            Repository(
                full_name=full_name,
                url=html_url,
                description=item.get("description") or "",
                language=item.get("language") or "unknown",
                stars=item.get("stargazers_count", 0),
                open_issues=item.get("open_issues_count", 0),
                pushed_at=item.get("pushed_at", ""),
            )
        )
    return repos


def get_good_first_issues(repo_full_name: str, limit: int = 5) -> list[Issue]:
    """Fetch open, unassigned beginner issues via shared HttpClient (propagates ApiError)."""
    if "/" not in repo_full_name:
        return []

    per_page = _clamp_limit(limit)
    client = get_client()
    seen_urls: set[str] = set()
    issues: list[Issue] = []

    for label in BEGINNER_LABELS:
        data = client.get(
            f"{GITHUB_API}/repos/{repo_full_name}/issues",
            params={
                "state": "open",
                "assignee": "none",
                "labels": label,
                "per_page": per_page,
            },
        )
        if not isinstance(data, list):
            continue

        for item in data:
            if not isinstance(item, dict) or "pull_request" in item:
                continue
            title = item.get("title")
            url = item.get("html_url")
            if not title or not url or url in seen_urls:
                continue
            seen_urls.add(url)
            issues.append(
                Issue(
                    title=title,
                    url=url,
                    comments=item.get("comments", 0),
                    created_at=item.get("created_at", ""),
                    label=label,
                )
            )
            if len(issues) >= per_page:
                return issues

        # Stop checking fallback labels once the primary label returned results
        if issues:
            break

    return issues[:per_page]