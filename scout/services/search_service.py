"""Search + rank repositories."""
from scout.clients.github import search_repositories
from scout.models.repository import Repository


def find_repositories(topic: str, language: str | None = None, limit: int = 5) -> list[Repository]:
    """Search repos and rank by stars (already sorted by API)."""
    repos = search_repositories(topic, language=language, limit=limit)
    
    # If no repos are found, raise a specific error to help debug on Streamlit Cloud
    if not repos:
        from scout.config import GITHUB_TOKEN
        if not GITHUB_TOKEN:
            raise ValueError("GITHUB_TOKEN is missing from Streamlit Secrets!")
        elif not GITHUB_TOKEN.startswith("github_pat_"):
            raise ValueError(f"Invalid token format. Token starts with: {GITHUB_TOKEN[:8]}")
        else:
            raise ValueError("GitHub returned 0 repos. Token is likely expired, invalid, or lacks permissions.")
            
    return repos