"""Search + rank repositories."""
from scout.clients.github import search_repositories
from scout.models.repository import Repository


def find_repositories(topic: str, language: str | None = None, limit: int = 5) -> list[Repository]:
    """Search repos and rank by stars (already sorted by API)."""
    return search_repositories(topic, language=language, limit=limit)