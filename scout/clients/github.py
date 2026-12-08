"""GitHub API: repository search + verified 'good first issue' fetch."""
import logging
from typing import Optional

import requests

from scout.clients.base import get_client
from scout.config import GITHUB_API, GITHUB_TOKEN, REQUEST_TIMEOUT
from scout.models.repository import Issue, Repository

log = logging.getLogger(__name__)


def search_repositories(
    topic: str,
    language: Optional[str] = None,
    limit: int = 5,
) -> list[Repository]:
    """Search active, non-archived repos. Returns [] on any failure."""
    if not topic or not topic.strip():
        return []

    q = f"{topic.strip()} archived:false pushed:>2025-01-01"
    if language:
        q += f" language:{language}"

    data = get_client().get(
        f"{GITHUB_API}/search/repositories",
        params={"q": q, "sort": "stars", "order": "desc", "per_page": limit},
    )
    if not data or "items" not in data:
        return []

    return [
        Repository(
            full_name=item["full_name"],
            url=item["html_url"],
            description=item.get("description") or "",
            language=item.get("language") or "unknown",
            stars=item.get("stargazers_count", 0),
            open_issues=item.get("open_issues_count", 0),
            pushed_at=item.get("pushed_at", ""),
        )
        for item in data["items"]
    ]


def get_good_first_issues(repo_full_name: str, limit: int = 5) -> list[Issue]:
    """Fetch REAL open issues labeled 'good first issue'."""
    if "/" not in repo_full_name:
        return []

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "opensource-scout/0.2",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    # Use the labels query parameter directly — this is what worked in the raw test
    url = f"{GITHUB_API}/repos/{repo_full_name}/issues?state=open&labels=good first issue&per_page={limit}"
    
    try:
        res = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        if res.status_code != 200:
            return []
        data = res.json()
    except Exception:
        return []

    issues = []
    for item in data:
        if "pull_request" in item:
            continue
        issues.append(
            Issue(
                title=item["title"],
                url=item["html_url"],
                comments=item.get("comments", 0),
                created_at=item.get("created_at", ""),
            )
        )

    return issues[:limit]