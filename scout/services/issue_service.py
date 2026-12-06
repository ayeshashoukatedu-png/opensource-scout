"""Fetch and attach verified issues to repositories."""
from scout.clients.github import get_good_first_issues
from scout.models.repository import Repository


def attach_issues(repo: Repository) -> Repository:
    """Fetch real 'good first issue' issues and attach to repo."""
    repo.issues = get_good_first_issues(repo.full_name)
    return repo