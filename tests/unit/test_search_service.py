from unittest.mock import patch

from scout.models.repository import Repository
from scout.services.search_service import find_repositories


@patch("scout.services.search_service.search_repositories")
def test_find_repositories(mock_search):
    mock_search.return_value = [
        Repository("test/repo", "url", "desc", "Python", 100, 5, "2026")
    ]
    
    repos = find_repositories("test")
    
    assert len(repos) == 1
    mock_search.assert_called_once_with("test", language=None, limit=5)