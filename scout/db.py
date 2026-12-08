"""Supabase database persistence for saved repositories."""
import logging
from typing import Any

from supabase import Client, create_client

from scout.config import get_secret

log = logging.getLogger(__name__)


def _get_client() -> Client:
    url = get_secret("SUPABASE_URL")
    key = get_secret("SUPABASE_KEY")
    if not url or not key:
        raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in Secrets or .env.")
    return create_client(url, key)


def save_repo(repo: Any) -> bool:
    """Save a repository if not already stored. Returns True if inserted, False if duplicate."""
    client = _get_client()
    try:
        existing = (
            client.table("saved_repos")
            .select("full_name")
            .eq("full_name", repo.full_name)
            .execute()
        )
        if existing.data:
            return False

        client.table("saved_repos").insert(
            {
                "full_name": repo.full_name,
                "url": repo.url,
                "description": repo.description or "",
                "language": repo.language,
                "stars": repo.stars,
            }
        ).execute()
        return True
    except Exception as exc:  # noqa: BLE001
        msg = str(exc).lower()
        if "duplicate" in msg or "unique" in msg or "23505" in msg:
            return False
        log.exception("Supabase save_repo failed for %s", getattr(repo, "full_name", "unknown"))
        raise RuntimeError("Could not save repository to database.") from exc


def get_saved_repos() -> list[dict[str, Any]]:
    """Fetch all saved repositories ordered by stars descending."""
    try:
        client = _get_client()
        response = (
            client.table("saved_repos")
            .select("*")
            .order("stars", desc=True)
            .execute()
        )
        return response.data or []
    except Exception as exc:  # noqa: BLE001
        log.exception("Supabase get_saved_repos failed")
        raise RuntimeError("Unable to load saved repositories.") from exc


def delete_repo(full_name: str) -> None:
    """Remove a saved repository by full_name."""
    try:
        client = _get_client()
        client.table("saved_repos").delete().eq("full_name", full_name).execute()
    except Exception as exc:  # noqa: BLE001
        log.exception("Supabase delete_repo failed for %s", full_name)
        raise RuntimeError("Unable to remove saved repository.") from exc