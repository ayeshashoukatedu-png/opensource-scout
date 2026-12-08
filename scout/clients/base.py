"""Shared HTTP client for external APIs with retries and explicit ApiError handling."""
import logging
import time
from typing import Any

import requests

from scout.config import REQUEST_TIMEOUT, get_secret

log = logging.getLogger(__name__)


class ApiError(Exception):
    """Raised when an external API fails in a way the user should know about."""


class HttpClient:
    """Wraps requests.Session with auth, retries, and structured error mapping."""

    def __init__(self, token: str | None = None, max_retries: int = 3):
        self.token = token
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Accept": "application/vnd.github+json",
                "User-Agent": "opensource-scout/0.2",
            }
        )
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"
        self.max_retries = max_retries

    def get(self, url: str, params: dict[str, Any] | None = None) -> Any | None:
        for attempt in range(1, self.max_retries + 1):
            try:
                r = self.session.get(url, params=params, timeout=REQUEST_TIMEOUT)
                if r.status_code == 200:
                    return r.json()

                if r.status_code == 401:
                    raise ApiError("GitHub token is invalid or expired. Check your secrets.")
                if r.status_code == 403:
                    remaining = r.headers.get("X-RateLimit-Remaining", "?")
                    reset_ts = r.headers.get("X-RateLimit-Reset")
                    if remaining == "0":
                        hint = f" (resets at epoch {reset_ts})" if reset_ts else ""
                        raise ApiError(f"GitHub rate limit exceeded{hint}. Add or rotate GITHUB_TOKEN.")
                    raise ApiError("GitHub permission denied (403). Check token scopes.")
                if r.status_code == 422:
                    raise ApiError("Invalid GitHub search query (422). Simplify your search terms.")
                if r.status_code == 429:
                    retry_after = r.headers.get("Retry-After", "a few minutes")
                    raise ApiError(f"GitHub secondary rate limit hit. Wait {retry_after} and retry.")
                if r.status_code == 404:
                    return None

                if 500 <= r.status_code < 600 and attempt < self.max_retries:
                    time.sleep(2 ** attempt)
                    continue

                log.warning("GET %s -> %s", url, r.status_code)
                raise ApiError(f"GitHub API returned unexpected status {r.status_code}.")

            except ApiError:
                raise
            except requests.RequestException as e:
                log.warning("GET %s failed (%s), attempt %s/%s", url, e, attempt, self.max_retries)
                if attempt < self.max_retries:
                    time.sleep(2 ** attempt)
                else:
                    raise ApiError("Network error while contacting GitHub. Please try again.") from e
        return None


_client: HttpClient | None = None
_client_token: str | None = None


def get_client() -> HttpClient:
    """Return an HttpClient synced with the current GITHUB_TOKEN."""
    global _client, _client_token
    current_token = get_secret("GITHUB_TOKEN")
    if _client is None or _client_token != current_token:
        _client = HttpClient(token=current_token)
        _client_token = current_token
    return _client