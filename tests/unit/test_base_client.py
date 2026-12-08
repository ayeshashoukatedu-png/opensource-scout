import pytest
import responses
from scout.clients.base import HttpClient, ApiError
from scout.config import GITHUB_API

@responses.activate
def test_401_raises_api_error():
    responses.add(responses.GET, f"{GITHUB_API}/test", status=401)
    client = HttpClient()
    with pytest.raises(ApiError, match="token is invalid"):
        client.get(f"{GITHUB_API}/test")

@responses.activate
def test_403_rate_limit_raises_api_error():
    responses.add(
        responses.GET, f"{GITHUB_API}/test",
        status=403, headers={"X-RateLimit-Remaining": "0"}
    )
    client = HttpClient()
    with pytest.raises(ApiError, match="rate limit exceeded"): # Changed to lowercase
        client.get(f"{GITHUB_API}/test")

@responses.activate
def test_404_returns_none():
    responses.add(responses.GET, f"{GITHUB_API}/test", status=404)
    client = HttpClient()
    assert client.get(f"{GITHUB_API}/test") is None
