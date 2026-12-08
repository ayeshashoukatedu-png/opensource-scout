import responses
from scout.clients.github import search_repositories, get_good_first_issues
from scout.config import GITHUB_API

@responses.activate
def test_search_repositories_builds_correct_query():
    # Mock the API response
    responses.add(
        responses.GET,
        f"{GITHUB_API}/search/repositories",
        json={
            "items": [{
                "full_name": "test/repo", "html_url": "url", "description": "desc",
                "language": "Python", "stargazers_count": 10, "open_issues_count": 1, "pushed_at": "2026"
            }]
        },
        status=200
    )
    
    repos = search_repositories("python")
    assert len(repos) == 1
    
    # FIX C6: Verify the query actually contains the archived filter
    request_url = responses.calls[0].request.url
    assert "archived%3Afalse" in request_url or "archived:false" in request_url

@responses.activate
def test_get_good_first_issues_filters_prs():
    responses.add(
        responses.GET,
        f"{GITHUB_API}/repos/test/repo/issues?state=open&labels=good first issue&per_page=5",
        json=[
            {"title": "Real Issue", "html_url": "url1", "comments": 2, "created_at": "2026"},
            {"title": "PR", "html_url": "url2", "comments": 0, "created_at": "2026", "pull_request": {}}
        ],
        status=200
    )
    
    issues = get_good_first_issues("test/repo", limit=5)
    assert len(issues) == 1
    assert issues[0].title == "Real Issue"