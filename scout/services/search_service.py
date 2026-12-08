"""Search + rank repositories."""
import logging

from scout.clients.github import search_repositories
from scout.models.repository import Repository

log = logging.getLogger(__name__)


def find_repositories(topic: str, language: str | None = None, limit: int = 5) -> list[Repository]:
    """Search repos and rank by stars."""
    log.info(f"Searching GitHub for: '{topic}' (language: {language})")
    repos = search_repositories(topic, language=language, limit=limit)
    log.info(f"Found {len(repos)} repos for '{topic}'")
    return repos