import pytest

from scout.clients import base
from scout.models.repository import Repository


@pytest.fixture(autouse=True)
def clear_client_cache():
    """Reset the singleton client between tests so they are isolated."""
    base._client = None
    yield
    base._client = None

@pytest.fixture
def sample_repo():
    return Repository(
        full_name="test/repo",
        url="https://github.com/test/repo",
        description="A test repository",
        language="Python",
        stars=100,
        open_issues=5,
        pushed_at="2026-01-01T00:00:00Z",
    )