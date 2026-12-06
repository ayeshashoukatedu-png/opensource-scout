import responses

from scout.clients.github import get_good_first_issues, search_repositories
from scout.config import GITHUB_API


@responses.activate
def test_search_repositories_success():
    responses.add(
        responses.GET,
        f"{GITHUB_API}/search/repositories",
        json={
            "items": [
                {
                    "full_name": "test/repo",
                    "html_url": "https://github.com/test/repo",
                    "description": "A test repo",
                    "language": "Python",
                    "stargazers_count": 123,
                    "open_issues_count": 5,
                    "pushed_at": "2026-01-01T00:00:00Z"
                }
            ]
        },
        status=200
    )
    
    repos = search_repositories("test")
    assert len(repos) == 1
    assert repos[0].full_name == "test/repo"
    assert repos[0].stars == 123

@responses.activate
def test_search_repositories_rate_limit():
    responses.add(responses.GET, f"{GITHUB_API}/search/repositories", status=403)
    repos = search_repositories("test")
    assert repos == []

@responses.activate
def test_get_good_first_issues_filters_pull_requests():
    responses.add(
        responses.GET,
        f"{GITHUB_API}/repos/test/repo/issues",
        json=[
            {
                "title": "Fix bug",
                "html_url": "https://github.com/test/repo/issues/1",
                "comments": 2,
                "created_at": "2026-01-01"
            },
            {
                "title": "Feature PR",
                "html_url": "https://github.com/test/repo/pull/2",
                "comments": 0,
                "created_at": "2026-01-02",
                "pull_request": {"url": "..."}  # Must be excluded
            }
        ],
        status=200
    )
    
    issues = get_good_first_issues("test/repo")
    assert len(issues) == 1
    assert issues[0].title == "Fix bug"