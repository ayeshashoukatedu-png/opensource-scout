"""Shared HTTP client for all external APIs."""
import logging
import time
from typing import Any, Optional

import requests

from scout.config import GITHUB_TOKEN, REQUEST_TIMEOUT

log = logging.getLogger(__name__)

class ApiError(Exception):
    """Raised when an external API fails in a way the user should know about."""
    pass

class HttpClient:
    """Wraps requests.Session with auth, retries, and safe failures."""

    def __init__(self, token: Optional[str] = None, max_retries: int = 3):
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/vnd.github+json",
            "User-Agent": "opensource-scout/0.2",
        })
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"
        self.max_retries = max_retries

    def get(self, url: str, params: Optional[dict] = None) -> Optional[Any]:
        for attempt in range(1, self.max_retries + 1):
            try:
                r = self.session.get(url, params=params, timeout=REQUEST_TIMEOUT)
                if r.status_code == 200:
                    return r.json()
                
                # FIX C4: Raise explicit errors instead of failing silently
                if r.status_code == 401:
                    raise ApiError("GitHub Token is invalid or expired. Please update Streamlit Secrets.")
                if r.status_code == 403:
                    remaining = r.headers.get("X-RateLimit-Remaining", "?")
                    if remaining == "0":
                        raise ApiError("GitHub Rate Limit Exceeded. Try again in an hour or add a new token.")
                    raise ApiError("GitHub Permission Denied. Check your token scopes.")
                if r.status_code == 429:
                    raise ApiError("GitHub secondary rate limit hit. Please wait a few minutes.")
                
                if r.status_code == 404:
                    return None # Genuinely not found, safe to return None
                    
                if 500 <= r.status_code < 600 and attempt < self.max_retries:
                    time.sleep(2 ** attempt)
                    continue
                
                log.warning("GET %s -> %s", url, r.status_code)
                return None
                
            except requests.RequestException as e:
                log.warning("GET %s failed (%s), attempt %s", url, e, attempt)
                if attempt < self.max_retries:
                    time.sleep(2 ** attempt)
        return None


_client: Optional[HttpClient] = None

def get_client() -> HttpClient:
    global _client
    if _client is None:
        _client = HttpClient(token=GITHUB_TOKEN)
    return _client