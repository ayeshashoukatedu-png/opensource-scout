"""GitHub API: repository search + verified 'good first issue' fetch."""
import logging
from typing import Optional

from scout.clients.base import get_client
from scout.config import GITHUB_API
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

    # FIX C5: Added archived:false so roadmaps and dead repos don't appear
    q = f"{topic.strip()} archived:false"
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
    """Fetch REAL open issues labeled 'good first issue'. Returns [] on failure."""
    if "/" not in repo_full_name:
        return []

    # FIX C4: Removed "help wanted" so we don't mislabel maintainer work as beginner work
    labels_to_try = ["good first issue", "Good First Issue", "good-first-issue"]
    
    for label in labels_to_try:
        data = get_client().get(
            f"{GITHUB_API}/repos/{repo_full_name}/issues",
            params={
                "labels": label,
                "state": "open",
                "assignee": "none", # FIX P2: Only get unassigned issues
                "per_page": limit + 5, # FIX C7: Fetch extra to account for PRs
                "sort": "created",
                "direction": "desc",
            },
        )
        
        if data:
            issues = [
                Issue(
                    title=item["title"],
                    url=item["html_url"],
                    comments=item.get("comments", 0),
                    created_at=item.get("created_at", ""),
                )
                for item in data
                if "pull_request" not in item
            ]
            if issues:
                return issues[:limit] # Return exactly the limit after filtering PRs

    return []