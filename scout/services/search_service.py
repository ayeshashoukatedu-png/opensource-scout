"""Search repositories via GitHub client."""
import logging

from scout.clients.github import search_repositories
from scout.models.repository import Repository

log = logging.getLogger(__name__)


def find_repositories(topic: str, language: str | None = None, limit: int = 5) -> list[Repository]:
    """Search active repositories and return them ordered by stars."""
    clean_topic = (topic or "").strip()
    clean_lang = language.strip() if language and language.strip() else None
    log.info("Searching GitHub for '%s' (language=%s, limit=%s)", clean_topic, clean_lang, limit)
    repos = search_repositories(clean_topic, language=clean_lang, limit=limit)
    log.info("Found %d repos for '%s'", len(repos), clean_topic)
    return repos